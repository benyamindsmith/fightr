# UFC Fight Results and Event Metadata

A dataset containing UFC fight-level information, including event
details, fighter names, fight outcomes, weight classes, methods of
victory, round and time information, referees, and selected judging
details. Each row represents one scheduled or completed UFC bout.

## Format

A data frame with 17 variables:

- fight_url:

  Character. URL for the fight details page on UFCStats.

- event_name_succ:

  Numeric. Number of successful strikes or actions associated with the
  event name field, if parsed from source tables. Often missing.

- event_name_att:

  Numeric. Number of attempted strikes or actions associated with the
  event name field, if parsed from source tables. Often missing.

- date:

  Date. Date of the UFC event.

- location:

  Character. Event location, usually formatted as city and country or
  city and state.

- f1_name:

  Character. Name of the first listed fighter.

- f1_result:

  Character. Result for the first listed fighter, typically \`"W"\` for
  win or \`"L"\` for loss. Missing for scheduled or incomplete bouts.

- f2_name:

  Character. Name of the second listed fighter.

- f2_result:

  Character. Result for the second listed fighter, typically \`"W"\` for
  win or \`"L"\` for loss. Missing for scheduled or incomplete bouts.

- weight_class:

  Character. Weight class or bout category, such as \`"Bantamweight
  Bout"\` or \`"Heavyweight Bout"\`.

- method:

  Character. Method of victory, such as \`"Decision - Unanimous"\`,
  \`"KO/TKO"\`, or \`"Submission"\`. Missing for scheduled or incomplete
  bouts.

- round:

  Numeric. Round in which the fight ended. Missing for scheduled or
  incomplete bouts.

- time:

  Period. Time elapsed in the final round when the fight ended. Missing
  for scheduled or incomplete bouts.

- time_format:

  Character. Scheduled fight format, such as \`"3 Rnd (5-5-5)"\` or \`"5
  Rnd (5-5-5-5-5)"\`.

- referee:

  Character. Name of the referee. Missing for scheduled or incomplete
  bouts.

- judging_details_succ:

  Numeric. Successful or winning-side judging detail extracted from the
  source, where available. Often missing for non-decision fights or
  incomplete bouts.

- judging_details_att:

  Numeric. Attempted or opposing-side judging detail extracted from the
  source, where available. Often missing for non-decision fights or
  incomplete bouts.

A data frame with 17 variables:

- fight_url:

  Character. URL for the fight details page on UFCStats.

- event_name_succ:

  Numeric. Number of successful strikes or actions associated with the
  event name field, if parsed from source tables. Often missing.

- event_name_att:

  Numeric. Number of attempted strikes or actions associated with the
  event name field, if parsed from source tables. Often missing.

- date:

  Date. Date of the UFC event.

- location:

  Character. Event location, usually formatted as city and country or
  city and state.

- f1_name:

  Character. Name of the first listed fighter.

- f1_result:

  Character. Result for the first listed fighter, typically \`"W"\` for
  win or \`"L"\` for loss. Missing for scheduled or incomplete bouts.

- f2_name:

  Character. Name of the second listed fighter.

- f2_result:

  Character. Result for the second listed fighter, typically \`"W"\` for
  win or \`"L"\` for loss. Missing for scheduled or incomplete bouts.

- weight_class:

  Character. Weight class or bout category, such as \`"Bantamweight
  Bout"\` or \`"Heavyweight Bout"\`.

- method:

  Character. Method of victory, such as \`"Decision - Unanimous"\`,
  \`"KO/TKO"\`, or \`"Submission"\`. Missing for scheduled or incomplete
  bouts.

- round:

  Numeric. Round in which the fight ended. Missing for scheduled or
  incomplete bouts.

- time:

  Period. Time elapsed in the final round when the fight ended. Missing
  for scheduled or incomplete bouts.

- time_format:

  Character. Scheduled fight format, such as \`"3 Rnd (5-5-5)"\` or \`"5
  Rnd (5-5-5-5-5)"\`.

- referee:

  Character. Name of the referee. Missing for scheduled or incomplete
  bouts.

- judging_details_succ:

  Numeric. Successful or winning-side judging detail extracted from the
  source, where available. Often missing for non-decision fights or
  incomplete bouts.

- judging_details_att:

  Numeric. Attempted or opposing-side judging detail extracted from the
  source, where available. Often missing for non-decision fights or
  incomplete bouts.

## Source

UFCStats, <http://www.ufcstats.com/>

UFCStats, <http://www.ufcstats.com/>

## Details

The dataset includes both historical fights and scheduled future bouts.
For future or incomplete fights, result-related fields such as winner,
method, round, time, referee, and judging details may be missing.
