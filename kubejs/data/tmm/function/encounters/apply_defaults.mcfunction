# Apply pack default once to each world; preserve later operator changes.
# Native Born in Chaos 1.7.6 natural spawn predicate AND bad-feeling warning check this rule.
execute unless data storage tmm:encounter_policy {nightmare_stalker_default_applied:1b} run execute store success storage tmm:encounter_policy nightmare_stalker_default_applied byte 1 run gamerule theappearanceoftheNightmareStalker false
