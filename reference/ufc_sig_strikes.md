# UFC Round-by-Round Significant Strikes Data

A dataset containing round-by-round significant strike statistics for
UFC fights, broken down by target area (head, body, leg) and fighting
position (distance, clinch, ground). Each row represents one fighter's
performance in a single round of a bout.

## Format

A tibble with 26 variables:

- event_id:

  Character. Unique identifier for the UFC event.

- event_name:

  Character. Official name of the UFC event.

- event_date:

  Date. Date on which the event took place.

- event_location:

  Character. City, state/province, and country where the event was held.

- fight_id:

  Character. Unique identifier for the individual bout.

- weight_class:

  Character. Weight division of the bout (e.g., \`"Middleweight"\`).

- method:

  Character. Method of victory for the bout (e.g., \`"U-DEC"\`,
  \`"KO/TKO"\`, \`"SUB"\`).

- round:

  Numeric. Round number within the bout (1 to 5).

- fighter:

  Character. Full name of the fighter whose strike statistics are
  recorded in the row.

- opponent:

  Character. Full name of the opposing fighter.

- corner:

  Character. Assigned corner color for the fighter (\`"red"\` or
  \`"blue"\`).

- result:

  Character. Bout outcome for \`fighter\` (\`"W"\` for win, \`"L"\` for
  loss, \`"D"\` for draw, \`"NC"\` for no contest).

- sig_str_landed:

  Numeric. Total significant strikes landed in the round.

- sig_str_att:

  Numeric. Total significant strikes attempted in the round.

- head_landed:

  Numeric. Significant strikes landed to the opponent's head.

- head_att:

  Numeric. Significant strikes attempted to the opponent's head.

- body_landed:

  Numeric. Significant strikes landed to the opponent's body.

- body_att:

  Numeric. Significant strikes attempted to the opponent's body.

- leg_landed:

  Numeric. Significant strikes landed to the opponent's legs.

- leg_att:

  Numeric. Significant strikes attempted to the opponent's legs.

- distance_landed:

  Numeric. Significant strikes landed from fighting distance.

- distance_att:

  Numeric. Significant strikes attempted from fighting distance.

- clinch_landed:

  Numeric. Significant strikes landed in the clinch.

- clinch_att:

  Numeric. Significant strikes attempted in the clinch.

- ground_landed:

  Numeric. Significant strikes landed on the ground.

- ground_att:

  Numeric. Significant strikes attempted on the ground.

## Source

UFCStats (<http://ufcstats.com/>).
