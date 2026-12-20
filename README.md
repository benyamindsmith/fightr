
# fightr
[![Featured on TidyTuesday](https://img.shields.io/badge/TidyTuesday-2026/07/07-276DC3?style=flat-square&logo=r&logoColor=white&labelColor=1A162D)](https://github.com/rfordatascience/tidytuesday/tree/main/data/2026/2026-07-07)
<img align="right" height="200"  alt="fightr_logo" src="https://github.com/user-attachments/assets/6762a070-a4fa-426c-9f6e-05ca5613bb8b" />

**fightr** is a statistical framework for analyzing combat sports data in R. 

Because the landscape of mixed martial arts changes weekly, shipping static data inside a package quickly becomes obsolete. `fightr` solves this by utilizing a CRAN-compliant local caching architecture to dynamically fetch the latest UFC data from GitHub. 

Beyond data retrieval, `fightr` provides a robust, mathematically rigorous modeling suite to estimate latent fighter ability parameters and predict bout outcomes using advanced maximum likelihood estimation techniques and network subgraphing.

## Installation

```r
# install.packages("devtools")
devtools::install_github("benyamindsmith/fightr")
```

## 1. Dynamic Data Retrieval

`fightr` provides seamless access to three core, dynamically updated datasets (`ufc_athletes`, `ufc_fights`, and `ufcstats_data`). The package uses a polite caching mechanism—if the data is missing or stale (older than 7 days), it automatically downloads the latest versions in the background.

```r
library(fightr)

# Loads from local cache, fetching updates automatically if needed
athletes <- get_ufc_data("ufc_athletes")
fights   <- get_ufc_data("ufc_fights")

# Force a manual refresh of all datasets
update_all_ufc_data()
```
### Data Model 

__Note:__ _For readability, related variable groups in `ufc_athletes` (43 columns) and `ultimate_ufc_dataset` (118 columns) are condensed. See `?ufc_athletes` and `?ultimate_ufc_dataset` for full variable listings. Because these tables originate from separate sources without a shared numeric ID, cross-table joins rely on fighter names and dates._

```mermaid
erDiagram
    direction LR

    %% Solid line  = exact key within one source (UFCStats / UFC.com)
    %% Dashed line = name match across sources

    UFC_INJURY_REPORT     |o..o|  UFC_ATHLETES          : "player = name"
    UFC_RANKINGS          }o--o|  UFC_ATHLETES          : "profile_url = url"
    UFC_RANKINGS_DATASET  }o..o|  UFC_ATHLETES          : "fighter = name"
    UFC_ATHLETES          |o..o|  UFCSTATS_DATA         : "name = name"
    UFCSTATS_DATA         ||--o{  UFC_FIGHTS            : "name = f1_name"
    UFCSTATS_DATA         ||--o{  UFC_FIGHTS            : "name = f2_name"
    UFCSTATS_DATA         ||--o{  UFC_SIG_STRIKES       : "name = fighter"
    UFC_FIGHTS            ||--o{  UFC_SIG_STRIKES       : "fight_url ID = fight_id"
    UFCSTATS_DATA         |o..o{  ULTIMATE_UFC_DATASET  : "name = R_fighter"
    UFCSTATS_DATA         |o..o{  ULTIMATE_UFC_DATASET  : "name = B_fighter"
    UFC_FIGHTS            ||..o|  ULTIMATE_UFC_DATASET  : "date + fighter pair"

    UFC_ATHLETES {
        chr    url                PK "ufc.com profile"
        chr    name                  "join key"
        chr    profile_name
        chr    nickname              "+ profile_nickname"
        chr    weight_class
        chr    status
        chr    place_of_birth
        dbl    age
        dbl    height                "in"
        dbl    weight                "lb"
        dbl    reach                 "+ leg_reach, in"
        date   octagon_debut
        chr    fighting_style
        chr    trains_at
        chr    wins                  "+ losses, draws"
        dbl    striking_rates        "landed, absorbed, defense"
        dbl    grappling_rates       "TD, sub, KD per 15 min"
        dbl    career_totals         "sig. strikes, takedowns"
        period average_fight_time
        dbl    position_splits       "standing, clinch, ground"
        dbl    method_splits         "KO/TKO, decision, sub"
    }

    UFCSTATS_DATA {
        chr  name  PK
        dbl  wins
        dbl  losses
        dbl  draws
        dbl  nc
        dbl  height   "in"
        dbl  weight   "lb"
        dbl  reach    "in"
        chr  stance
        date dob
        dbl  s_lp_m
        dbl  str_acc
        dbl  s_ap_m
        dbl  str_def
        dbl  td_avg
        dbl  td_acc
        dbl  td_def
        dbl  sub_avg
    }

    UFC_FIGHTS {
        chr    fight_url  PK
        date   date
        chr    location
        chr    f1_name    FK
        chr    f1_result
        chr    f2_name    FK
        chr    f2_result
        chr    weight_class
        chr    method
        dbl    round
        period time
        chr    time_format
        chr    referee
        dbl    judging_details_succ
        dbl    judging_details_att
    }

    UFC_SIG_STRIKES {
        chr  fight_id   PK,FK
        dbl  round      PK
        chr  fighter    PK,FK
        chr  opponent
        chr  corner
        chr  result
        chr  event_id
        chr  event_name
        date event_date
        chr  event_location
        chr  weight_class
        chr  method
        dbl  sig_str_landed  "+ _att"
        dbl  by_target       "head, body, leg"
        dbl  by_position     "distance, clinch, ground"
    }

    ULTIMATE_UFC_DATASET {
        date date        PK
        chr  R_fighter   PK,FK
        chr  B_fighter   PK,FK
        chr  Winner      "Red / Blue"
        chr  weight_class
        chr  gender
        lgl  title_bout
        dbl  no_of_rounds
        chr  location    "+ country"
        dbl  odds_ev     "R_/B_ odds, EV"
        dbl  physical    "age, height, reach, weight"
        dbl  prior_record "wins, losses, streaks"
        dbl  prior_averages "sig. str, TD, sub"
        dbl  ranks       "divisional + P4P"
        dbl  differences "Red minus Blue"
        chr  finish      "+ details, round, time"
        dbl  prop_odds   "dec, sub, KO"
    }

    UFC_RANKINGS {
        chr  division     PK
        int  rank            "0 = champion"
        chr  fighter_name PK
        chr  rank_change
        chr  profile_url  FK "ufc.com profile"
    }

    UFC_RANKINGS_DATASET {
        date date        PK
        chr  weightclass PK
        chr  fighter     PK,FK
        dbl  rank        "0 = champion"
    }

    UFC_INJURY_REPORT {
        chr player  FK
        chr injury
        chr status
    }
```
## 2. Statistical Modeling & Prop Probabilities

The core analytical engine of `fightr` is `model_fight_outcome()`. This function predicts the probability of a win and the specific method of victory (KO/TKO, Submission, Decision) for any hypothetical or scheduled matchup. 

It supports three distinct statistical frameworks:

* **Multinomial Logistic Regression (`"multinomial"`):** A baseline model utilizing 19 distinct fighter differentials (age, reach, striking/grappling metrics) to predict specific fight outcomes.
* **Bradley-Terry Network Model (`"bradley-terry"`):** A pairwise comparison model utilizing a Logit link function. It builds a historical degree-2 subgraph around the selected fighters to estimate unobserved ability parameters ($\lambda$), weighted by their individual historical prop rates.
* **Thurstone-Mosteller Network Model (`"thurstone-mosteller"`):** A variation of the pairwise comparison framework utilizing a Probit link function, assuming normally distributed latent performance levels.

### Example Usage

```r
library(fightr)

# Predict an outcome using the Bradley-Terry subgraph model
matchup_model <- model_fight_outcome(
  fighter1 = "Islam Makhachev",
  fighter2 = "Alexander Volkanovski",
  method_type = "bradley-terry"
)

# The function returns an S3 object containing the fitted model and predictions
print(matchup_model$method_probs)
```

### Integrated Visualization

By default, `model_fight_outcome()` generates a clean `ggplot2` visualization of the prop odds spread. The plot object is stored within the returned list for easy extraction and further customization.

```r
# Extract and display the probability chart
matchup_model$plot
```

## Roadmap

Future releases of `fightr` will continue to expand the analytical toolset:

* **Network Visualizations:** Integrated functions to map and plot the degree-2 subgraphs utilized by the Bradley-Terry and Thurstone-Mosteller models.
* **Live Odds Integration:** Fetching and comparing implied probabilities from live sportsbook data against the model's theoretical estimates to identify positive expected value (+EV) lines.
* **Model Diagnostics:** Exportable summary tables for parameter standard errors, AIC/BIC metrics, and goodness-of-fit tests for the underlying `multinom` and `BTm` objects.

## CRAN Compliance Note

`fightr` strictly adheres to CRAN repository policies regarding user data and file system modification. The package will **never** silently download data or write to your file system upon running `library(fightr)`. All downloads require an explicit function call by the user, and all cached data is stored safely in `tools::R_user_dir("fightr", which = "cache")`.

## Similar Works

- [ufcscrapR](https://github.com/DavesAnalytics/ufcscrapeR)
- [ufc-data](https://github.com/nlbair/ufc-data)
