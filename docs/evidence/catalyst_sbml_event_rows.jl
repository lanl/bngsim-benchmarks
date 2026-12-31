# Catalyst.jl (SBMLImporter): the state it reports at an output time where an SBML event fires.
#
# Builds each problem the way the harness's Catalyst worker does for an ode-sbml job
# (src/bench/julia/worker.jl: load_SBML, mtkcompile, saveat = the output grid, the
# importer's callbacks), and prints, for Nishio 2008 (BIOMD0000000571, ode-sbml member 8) and
# a two-species model with an exact answer (catalyst_sbml_event_rows_toy.xml):
# - the importer's event callback and its save_positions;
# - the integrator's state right after the step that lands on the event time, its
#   callbacks applied (stepped with init/step!);
# - the output rows around the event, as the benchmark solves it;
# - the saved steps around the event when every step is saved;
# - the same output rows with the event time given as a tstop;
# - the same output rows with the importer's callback rebuilt with save_positions
#   (false, true) -- the state after the assignment saved -- and the row the harness
#   would read there (the last saved point at the output time).
# Run it with the harness's pinned Julia and packages; see catalyst_sbml_event_rows.md.
using Catalyst, SBMLImporter, OrdinaryDiffEqDefault, SciMLBase
import ModelingToolkitBase as MTK
using Pkg

let deps = Dict(d.name => d.version for d in values(Pkg.dependencies()))
    for p in ("Catalyst", "SBMLImporter", "OrdinaryDiffEqDefault", "SciMLBase")
        println(p, " ", get(deps, p, nothing))
    end
end

function problem_of(path, t_end)
    rn, events = load_SBML(path)
    u0, p = Catalyst.get_u0_map(rn), Catalyst.get_parameter_map(rn)
    prob = ODEProblem(MTK.mtkcompile(ode_model(rn)), merge(Dict(u0), Dict(p)), (0.0, t_end))
    return prob, events
end

function describe_callbacks(events)
    cbs = (collect(events.continuous_callbacks)..., collect(events.discrete_callbacks)...)
    for cb in cbs
        println("  event callback: ", nameof(typeof(cb)), ", save_positions = ",
                Tuple(getfield(cb, :save_positions)))
    end
end

"The saved points from the last `before` at or before t0 to the first `after` past it."
function show_around(sol, sym, t0; before = 2, after = 2)
    i = searchsortedlast(sol.t, t0)
    for k in max(1, i - before + 1):min(length(sol.t), i + after)
        println("    t = ", rpad(repr(sol.t[k]), 22), sym, " = ", sol[sym][k])
    end
end

const TOY = joinpath(@__DIR__, "catalyst_sbml_event_rows_toy.xml")
for (path, sym, t_ev, t_end, rtol, atol) in (
        (ARGS[1], :Glucose, 500.0, 1000.0, 1e-6, 1e-15),  # ode-sbml member 8's protocol
        (TOY, :X, 5.0, 10.0, 1e-8, 1e-12))
    println("\n== ", basename(path), ": the event (time >= ", t_ev, ") assigns ", sym)
    prob, events = problem_of(path, t_end)
    describe_callbacks(events)
    integ = init(prob; reltol = rtol, abstol = atol, callback = events)
    while integ.t < t_ev
        step!(integ)
    end
    println("  the integrator after the step ", repr(integ.tprev), " -> ", repr(integ.t),
            ", its callbacks applied: ", sym, " = ", integ[sym])
    grid = collect(0.0:1.0:t_end)
    s1 = solve(prob; saveat = grid, reltol = rtol, abstol = atol, callback = events)
    println("  saveat = the output grid, as the benchmark solves it (", s1.retcode, ", ",
            length(s1.t), " saved points for ", length(grid), " output times):")
    show_around(s1, sym, t_ev)
    s2 = solve(prob; reltol = rtol, abstol = atol, callback = events)
    println("  every step saved (", s2.retcode, "):")
    show_around(s2, sym, t_ev)
    s3 = solve(prob; saveat = grid, reltol = rtol, abstol = atol, callback = events,
               tstops = [t_ev])
    println("  saveat = the output grid, tstops = [", t_ev, "] (", s3.retcode, "):")
    show_around(s3, sym, t_ev)
    saved = CallbackSet(events.continuous_callbacks...,
                        (DiscreteCallback(c.condition, c.affect!; initialize = c.initialize,
                                          finalize = c.finalize, save_positions = (false, true))
                         for c in events.discrete_callbacks)...)
    s4 = solve(prob; saveat = grid, reltol = rtol, abstol = atol, callback = saved)
    println("  saveat = the output grid, the callback with save_positions = (false, true) (",
            s4.retcode, ", ", length(s4.t), " saved points):")
    show_around(s4, sym, t_ev; before = 3)
    println("    the harness's row at t = ", t_ev, " (the last saved point there): ", sym, " = ",
            s4[sym][searchsortedlast(s4.t, t_ev)])
end
