# Official UFC Division and Pound-for-Pound Rankings

A dataset containing the official UFC athlete rankings across all weight
classes and pound-for-pound lists, scraped weekly from UFC.com.

## Format

A data frame with 5 variables:

- division:

  Character. Weight class or pound-for-pound division name (e.g.,
  `"Men's Pound-for-Pound Top Rank"`, `"Lightweight"`).

- rank:

  Integer. Athlete's current rank within the division. `0` denotes the
  reigning division champion (or top-featured P4P banner athlete), and
  `1` through `15` denote ranked contenders.

- fighter_name:

  Character. Full name of the ranked fighter.

- rank_change:

  Character. Weekly movement indicator relative to the previous ranking
  update (e.g., `"Rank increased by 1"`, `"NR"`, or empty string `""` if
  unchanged).

- profile_url:

  Character. Direct URL to the fighter's official UFC.com profile page.

## Source

<https://www.ufc.com/rankings>
