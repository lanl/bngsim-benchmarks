# Catalyst.jl's process: it loads one model and solves it on request
# (bench/capabilities/catalyst.py starts it and talks to it).
#
# Requests are JSON objects, one a line, on stdin; each gets one JSON line back on what
# was stdout. Everything any package prints goes to stderr instead. A solve reports its
# own seconds, measured here around the solve alone, so the messages are in no time.
const STARTED = time_ns()

using Catalyst, ReactionNetworkImporters, SBMLImporter
using JumpProcesses, OrdinaryDiffEqBDF, OrdinaryDiffEqDefault
using JSON, LinearAlgebra, LinearSolve, Random, SciMLBase, SparseArrays
import ModelingToolkitBase as MTK

const SII = SciMLBase.SymbolicIndexingInterface
const REPLIES = fdio(ccall(:dup, Cint, (Cint,), 1), true)
redirect_stdout(stderr)

seconds_since(t) = (time_ns() - t) / 1e9
reply(d) = (println(REPLIES, JSON.json(d)); flush(REPLIES))

"Where one compared quantity is in a solution: a state's index, else a constant's value,
else (index 0, value NaN) an observed quantity, read by its symbol."
struct Place
    index::Int
    value::Float64
    symbol::Symbol
end

"One loaded model. `sizes[j]` is the size species j's amount is divided by, or nothing."
mutable struct Loaded
    problem::Any
    algorithm::Any          # nothing: the solver Julia picks by itself
    options::Any
    grid::Vector{Float64}
    places::Vector{Place}
    sizes::Vector{Union{Nothing, Place}}
    pristine::Any           # what to copy afresh for every solve, or nothing
    solution::Any
    ensemble::Array{Float64, 3}
end

const MODEL = Ref{Loaded}()

function place(problem, s)
    s === nothing && return nothing
    i = SII.variable_index(problem, s)
    i === nothing || return Place(i, NaN, s)
    SII.is_parameter(problem, s) && return Place(0, Float64(problem.ps[s]), s)
    try
        SII.observed(problem, s)
        return Place(0, NaN, s)
    catch
        return nothing
    end
end

"What an event assigns: the left-hand sides of its importer's formulas."
assigned(facts) = Set(Symbol(strip(first(split(f, "=")))) for e in values(facts.events)
                      for f in e.formulas)

function read_net(r)
    rn = complete(loadrxnetwork(BNGNetwork(), r["path"]; name = :model, verbose = false))
    # The importer renames species; its own map gives each one's name in the .net.
    full = Dict(String(v) => k for (k, v) in get_varstonames(rn))
    return rn, nothing, [get(full, n, nothing) for n in r["species"]]
end

function read_sbml(r)
    # massaction is the importer's documented option for jump simulations, and only them.
    rn, events = r["kind"] == "ssa" ? load_SBML(r["path"]; massaction = true) :
                 load_SBML(r["path"])
    return rn, events, Symbol.(r["species"])
end

function build_problem(r, rn, grid)
    u0, p = Catalyst.get_u0_map(rn), Catalyst.get_parameter_map(rn)
    span = (Float64(r["t_start"]), Float64(r["t_end"]))
    if r["kind"] == "ssa"
        # No method is named, so JumpProcesses picks one. A jump is not saved by itself:
        # only the output times are, as for every other engine.
        problem = JumpProblem(rn, u0, span, p; save_positions = (false, false))
        return problem, SSAStepper(), (; saveat = grid), string(nameof(typeof(problem.aggregator)))
    end
    tuned = r["solver"] == "fbdf"
    jacobian = tuned ? (; jac = true, sparse = true) : (;)
    problem = r["format"] == "net" ? ODEProblem(rn, u0, span, p; jacobian...) :
              ODEProblem(MTK.mtkcompile(ode_model(rn)), merge(Dict(u0), Dict(p)), span;
                         jacobian...)
    options = (; saveat = grid, reltol = Float64(r["rtol"]), abstol = Float64(r["atol"]))
    r["max_steps"] === nothing || (options = (; options..., maxiters = Int(r["max_steps"])))
    r["max_step"] === nothing || (options = (; options..., dtmax = Float64(r["max_step"])))
    return problem, tuned ? FBDF(linsolve = KLUFactorization()) : nothing, options, r["solver"]
end

function load_model(r)
    t = time_ns()
    grid = Float64.(r["times"])
    rn, events, symbols = r["format"] == "net" ? read_net(r) : read_sbml(r)
    problem, algorithm, options, method = build_problem(r, rn, grid)
    events === nothing || (options = (; options..., callback = events))
    seconds = seconds_since(t)  # the rest is the benchmark's own bookkeeping

    places = [place(problem, s) for s in symbols]
    lost = [n for (n, q) in zip(r["species"], places) if q === nothing]
    isempty(lost) || error("Catalyst has no value for $(length(lost)) compared species " *
                           "(e.g. $(join(first(lost, 3), ", ")))")
    sizes = Vector{Union{Nothing, Place}}(nothing, length(symbols))
    pristine, by_size = nothing, String[]
    if r["format"] == "sbml"
        facts = SBMLImporter.parse_SBML(r["path"], r["kind"] == "ssa"; model_as_string = false)
        changed = assigned(facts)
        # A solve starts from the problem's own initial state, but an event that assigns
        # anything else leaves it assigned in the problem.
        if any(s -> SII.variable_index(problem, s) === nothing, changed)
            pristine = deepcopy(problem)
        end
        # The importer holds some species as amounts and some as concentrations.
        for (j, name) in enumerate(r["species"])
            species = facts.species[name]
            amount = species.unit == :Amount
            if r["output"] == "amount"
                amount || error("Catalyst holds $name as a concentration, not an amount")
            elseif amount
                size = place(problem, Symbol(species.compartment))
                size === nothing && error("Catalyst has no size for $(species.compartment)")
                size.index == 0 && !isnan(size.value) && size.symbol in changed &&
                    error("the harness cannot follow the size of $(size.symbol), which an " *
                          "event assigns")
                (size.index == 0 && size.value == 1) && continue
                sizes[j] = size
                push!(by_size, name)
            end
        end
    end
    MODEL[] = Loaded(problem, algorithm, options, grid, places, sizes, pristine, nothing,
                     zeros(0, 0, 0))
    return Dict("load_seconds" => seconds, "method" => method, "species" => length(species(rn)),
                "reactions" => length(reactions(rn)), "copied_each_solve" => pristine !== nothing,
                "amount_over_size" => by_size)
end

solve_problem(problem, ::Nothing, options) = solve(problem; options...)
solve_problem(problem, algorithm, options) = solve(problem, algorithm; options...)

"The problem to solve next: a fresh copy where an event changes the problem itself."
next_problem(m) = m.pristine === nothing ? m.problem : deepcopy(m.pristine)

function check(solution)
    SciMLBase.successful_retcode(solution) ||
        error("the solver stopped at t = $(solution.t[end]) with return code $(solution.retcode)")
    return solution
end

"Each output time's row in the solution: the last one there, so after any event at it."
function rows(solution, grid)
    tol = 1e-9 * max(1.0, maximum(abs, grid))
    out = [searchsortedlast(solution.t, g + tol) for g in grid]
    for (k, g) in zip(out, grid)
        (k > 0 && abs(solution.t[k] - g) <= tol) || error("no output at t = $g")
    end
    return out
end

function solve_once(_)
    m = MODEL[]
    problem = next_problem(m)
    t = time_ns()
    solution = solve_problem(problem, m.algorithm, m.options)
    seconds = seconds_since(t)
    m.solution = check(solution)
    return Dict("seconds" => seconds)
end

"One quantity at the output times, whose rows in the solution are `at`."
function values_at(solution, q::Place, at)
    q.index > 0 && return [solution.u[k][q.index] for k in at]
    isnan(q.value) || return fill(q.value, length(at))
    return solution[q.symbol][at]
end

"One solution at the output times, into `out` (species, times)."
function fill_states!(out, solution, m, at)
    @inbounds for (k, row) in enumerate(at)
        u = solution.u[row]
        for (j, q) in enumerate(m.places)
            out[j, k] = q.index > 0 ? u[q.index] : q.value
        end
    end
    for (j, q) in enumerate(m.places)
        q.index == 0 && isnan(q.value) && (out[j, :] = values_at(solution, q, at))
    end
    return out
end

"The last solve's trajectory, written as Float64 in C order (times, species)."
function write_solution(r)
    m = MODEL[]
    out = zeros(length(m.places), length(m.grid))
    at = rows(m.solution, m.grid)
    fill_states!(out, m.solution, m, at)
    for (j, size) in enumerate(m.sizes)
        size === nothing || (out[j, :] ./= values_at(m.solution, size, at))
    end
    write(r["out"], out)
    return Dict("shape" => [length(m.grid), length(m.places)])
end

# DefaultODEAlgorithm's methods, in its order.
const DEFAULT_METHODS = ["Tsit5", "Vern7", "Rosenbrock23", "Rodas5P", "FBDF", "FBDF with GMRES"]

"What the last solve did: the methods an automatic choice used, and its counters."
function describe(_)
    s = MODEL[].solution
    out = Dict{String, Any}()
    if hasproperty(s, :alg_choice) && s.alg_choice !== nothing
        out["methods_used"] = [DEFAULT_METHODS[i] for i in sort(unique(s.alg_choice)) if i > 0]
    end
    if hasproperty(s, :stats) && s.stats !== nothing
        out["solver_stats"] = Dict("n_steps" => s.stats.naccept + s.stats.nreject,
                                   "n_rhs_evals" => s.stats.nf, "n_jac_evals" => s.stats.njacs)
    end
    return out
end

"`n` trajectories, the i-th from seed `seed + i - 1`, as one (species, times, n) array:
filling the array is part of the time, as it is for every engine's ensemble. Copying a
problem that events change is not."
function sample(r)
    m = MODEL[]
    n, seed = Int(r["n"]), Int(r["seed"])
    m.ensemble = zeros(0, 0, 0)
    t = time_ns()
    out = Array{Float64, 3}(undef, length(m.places), length(m.grid), n)
    seconds = seconds_since(t)
    for i in 1:n
        problem = next_problem(m)
        t = time_ns()
        Random.seed!(seed + i - 1)
        solution = check(solve_problem(problem, m.algorithm, m.options))
        fill_states!(view(out, :, :, i), solution, m, rows(solution, m.grid))
        seconds += seconds_since(t)
    end
    m.ensemble = out
    return Dict("seconds" => seconds)
end

"The last ensemble, written as Float64 in C order (trajectories, times, species)."
function write_ensemble(r)
    m = MODEL[]
    shape = reverse(collect(size(m.ensemble)))
    write(r["out"], m.ensemble)
    m.ensemble = zeros(0, 0, 0)
    return Dict("shape" => shape)
end

const COMMANDS = Dict("load" => load_model, "solve" => solve_once, "describe" => describe,
                      "trajectory" => write_solution, "ensemble" => sample,
                      "trajectories" => write_ensemble)

function serve()
    BLAS.set_num_threads(1)
    reply(Dict("ready" => true, "startup_seconds" => seconds_since(STARTED),
               "julia" => string(VERSION), "catalyst" => string(pkgversion(Catalyst))))
    for line in eachline(stdin)
        r = JSON.parse(line)
        try
            # The latest world: loading a model defines the functions its solve calls.
            reply(merge(Dict{String, Any}("ok" => true),
                        Base.invokelatest(COMMANDS[r["do"]], r)))
        catch e
            showerror(stderr, e, catch_backtrace())
            println(stderr)
            message = replace(first(sprint(showerror, e), 600), r"\s+" => " ")
            reply(Dict("ok" => false, "error" => message))
        end
    end
end

serve()
