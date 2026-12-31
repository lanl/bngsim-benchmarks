#!/bin/bash
# SBMLImporter: an SBML event's output row holds the state from before its assignment.
#
# Needs Julia 1.10 or newer. With $BENCH_JULIA_HOME set (the bngsim-benchmarks pixi
# environment) it runs the benchmark's pinned Julia and packages; otherwise it runs
# `julia` from PATH in a fresh project with the versions below added.
# Writes toy.xml and downloads BIOMD0000000571 into the current directory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cat > toy.xml <<'XML'
<?xml version="1.0" encoding="UTF-8"?>
<sbml xmlns="http://www.sbml.org/sbml/level3/version2/core" level="3" version="2">
  <model id="toy">
    <listOfCompartments>
      <compartment id="c" size="1" constant="true" spatialDimensions="3"/>
    </listOfCompartments>
    <listOfSpecies>
      <species id="X" compartment="c" initialConcentration="0.2" hasOnlySubstanceUnits="false" boundaryCondition="false" constant="false"/>
      <species id="Y" compartment="c" initialConcentration="0" hasOnlySubstanceUnits="false" boundaryCondition="false" constant="false"/>
    </listOfSpecies>
    <listOfParameters>
      <parameter id="k" value="0.01" constant="true"/>
    </listOfParameters>
    <listOfReactions>
      <reaction id="r1" reversible="false">
        <listOfReactants><speciesReference species="X" stoichiometry="1" constant="true"/></listOfReactants>
        <listOfProducts><speciesReference species="Y" stoichiometry="1" constant="true"/></listOfProducts>
        <kineticLaw><math xmlns="http://www.w3.org/1998/Math/MathML"><apply><times/><ci>k</ci><ci>X</ci></apply></math></kineticLaw>
      </reaction>
    </listOfReactions>
    <listOfEvents>
      <event id="e" useValuesFromTriggerTime="true">
        <trigger initialValue="false" persistent="true">
          <math xmlns="http://www.w3.org/1998/Math/MathML"><apply><geq/><csymbol encoding="text" definitionURL="http://www.sbml.org/sbml/symbols/time">t</csymbol><cn type="integer">5</cn></apply></math>
        </trigger>
        <listOfEventAssignments>
          <eventAssignment variable="X"><math xmlns="http://www.w3.org/1998/Math/MathML"><cn type="integer">0</cn></math></eventAssignment>
        </listOfEventAssignments>
      </event>
    </listOfEvents>
  </model>
</sbml>
XML
cat > repro.jl <<'JL'
using Downloads, SHA
using Catalyst, SBMLImporter, OrdinaryDiffEqDefault, SciMLBase
import ModelingToolkitBase as MTK
using Pkg
deps = Dict(d.name => d.version for d in values(Pkg.dependencies()))
println("SBMLImporter ", deps["SBMLImporter"], " (Catalyst ", deps["Catalyst"], ", OrdinaryDiffEqDefault ",
        deps["OrdinaryDiffEqDefault"], ", Julia ", VERSION, ")")

const URL = "https://raw.githubusercontent.com/sys-bio/temp-biomodels/" *
            "6a09daf46af1bb89e4857436b623a7b8720863ad/final/BIOMD0000000571/BIOMD0000000571_url.xml"
const SHA256 = "9410de3b8aff1ec7826b0fd9ff5cbc16647d9709aa5097ddc3a5b14ebeaf5cf5"
isfile("BIOMD0000000571_url.xml") || Downloads.download(URL, "BIOMD0000000571_url.xml")
bytes2hex(open(sha256, "BIOMD0000000571_url.xml")) == SHA256 || error("BIOMD0000000571: sha256 mismatch")

# As the benchmark builds it: load_SBML, mtkcompile, the importer's callbacks, saveat = the output grid.
function check_model(path, sym, t_ev, t_end, rtol, atol)
    rn, cb = load_SBML(path)
    u0, p = Catalyst.get_u0_map(rn), Catalyst.get_parameter_map(rn)
    prob = ODEProblem(MTK.mtkcompile(ode_model(rn)), merge(Dict(u0), Dict(p)), (0.0, t_end))
    for c in cb.discrete_callbacks
        println("  event callback: ", nameof(typeof(c)), ", save_positions = ", Tuple(c.save_positions))
    end
    # The integrator's state right after the step that lands on the event time (callbacks applied).
    integ = init(prob; reltol = rtol, abstol = atol, callback = cb)
    while integ.t < t_ev
        step!(integ)
    end
    after = integ[sym]
    println("  integrator at t = ", integ.t, " after its callbacks: ", sym, " = ", after)
    sol = solve(prob; saveat = collect(0.0:1.0:t_end), reltol = rtol, abstol = atol, callback = cb)
    k = findlast(==(t_ev), sol.t)
    for j in k-1:k+1
        println("  saveat row t = ", sol.t[j], ": ", sym, " = ", sol[sym][j])
    end
    return after, sol[sym][k]
end

println("\ntoy.xml: X -> Y at rate 0.01 X from X = 0.2; event time >= 5 sets X = 0 (exact: X(5) = 0)")
a1, r1 = check_model("toy.xml", :X, 5.0, 10.0, 1e-8, 1e-12)
println("\nBIOMD0000000571 (Nishio 2008): event time >= 500 sets Glucose = 2e-9 (from 0.2)")
a2, r2 = check_model("BIOMD0000000571_url.xml", :Glucose, 500.0, 1000.0, 1e-6, 1e-15)
println()
if r1 > 0.1 && a1 == 0 && r2 > 0.1 && a2 < 1e-8
    println("REPRODUCED: the event is applied at its time (toy X = $a1, Glucose = $a2 right after it), ",
            "but the saved row at that time holds the state before it (toy X(5) = $r1, Glucose(500) = $r2)")
else
    println("NOT REPRODUCED: toy X(5) = $r1 (after the event $a1); Glucose(500) = $r2 (after the event $a2)")
end
JL
if [ -n "${BENCH_JULIA_HOME:-}" ]; then
  root=$(cd "$here/../../.." && pwd)
  for v in $(env | grep -o '^JULIA_[A-Z_]*'); do unset "$v"; done
  mkdir -p julia-depot
  JULIA_DEPOT_PATH="$PWD/julia-depot:$BENCH_JULIA_HOME/depot:" JULIA_LOAD_PATH="@:@stdlib" \
    JULIA_PROJECT="$root/src/bench/julia" JULIA_PKG_OFFLINE=true \
    exec "$BENCH_JULIA_HOME/julia-1.13.6/bin/julia" --startup-file=no repro.jl
fi
proj=$(mktemp -d)
julia --startup-file=no --project="$proj" -e 'using Pkg; Pkg.add([
  PackageSpec(name="SBMLImporter", version="4.4.1"), PackageSpec(name="Catalyst", version="17.2.1"),
  PackageSpec(name="OrdinaryDiffEqDefault", version="2.6.4"), PackageSpec(name="ModelingToolkitBase"),
  PackageSpec(name="SciMLBase")])'
exec julia --startup-file=no --project="$proj" repro.jl
