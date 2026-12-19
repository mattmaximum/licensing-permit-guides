# Cycle 101 plan — roofing-fl permits.html exemption rewrite (mandatory fix)

- Problem: permits.html says non-structural roof replacement "may be exempt" without the
  conditions the Hillsborough source attaches to it.
- Fix: rewrite the "Example: Hillsborough County exemptions" section so every condition is
  stated, each verbatim-supported by the saved source
  (research/sources/official-hillsborough-work-exempt-from-permits.html).
- Conditions to state (all verified verbatim in saved source):
  1. single-family residence only (HB 803 / FSS 553.79(g))
  2. work must be non-structural
  3. value under $7,500 ($7,500 or greater -> not exempt)
  4. not partially/entirely in a flood hazard area
  5. excludes electrical, plumbing, structural, mechanical or gas work
  6. exemption application still required (HillsGovHub; owner or owner's contractor applies;
     contract/scope documentation submitted)
  7. scope may not be divided into multiple projects to evade requirements
  8. if project does not meet exemptions, a permit will be required
- Rule clarification applied: $7,500 is a legal threshold quoted from the source -> allowed.
  Service prices/fees/cost estimates -> still banned.
- Drafting delegated (job c101-exemption-rewrite); orchestrator splices, validates
  (href set, verbatim substrings, html-validate), commits, pushes if green.