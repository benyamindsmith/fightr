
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

__Note:__ _For readability, related variable groups in `ufc_athletes` (43 columns) and `ultimate_ufc_dataset` (118 columns) are condensed. See ?ufc_athletes and ?ultimate_ufc_dataset for full variable listings. Because these tables originate from separate sources without a shared numeric ID, cross-table joins rely on fighter names and dates._

```mermaid
erDiagram
    direction LR

    UFC_ATHLETES ||--o| UFCSTATS_DATA : "matches on name"
    UFC_ATHLETES ||--o{ UFC_RANKINGS_DATASET : "matches on fighter"
    UFCSTATS_DATA ||--o{ UFC_FIGHTS : "f1_name or f2_name"
    UFCSTATS_DATA ||--o{ ULTIMATE_UFC_DATASET : "R_fighter or B_fighter"
    UFC_FIGHTS ||--o| ULTIMATE_UFC_DATASET : "date and fighter pair"
    UFC_RANKINGS_DATASET }o--o{ UFC_FIGHTS : "as-of date and weightclass"

    UFC_ATHLETES {
        string url PK
        string name
        string profile_name
        string nickname
        string weight_class
        string status
        string place_of_birth
        int age
        float height
        float weight
        float reach
        float leg_reach
        date octagon_debut
        string fighting_style
        string trains_at
        int wins_losses_draws
        float sig_str_landed_absorbed
        float td_sub_knockdown_avg
        float pos_and_method_splits
    }

    UFCSTATS_DATA {
        string name PK
        int wins
        int losses
        int draws
        int nc
        float height
        float weight
        float reach
        string stance
        date dob
        float s_lp_m
        float str_acc
        float s_ap_m
        float str_def
        float td_avg
        float td_acc
        float td_def
        float sub_avg
    }

    UFC_RANKINGS_DATASET {
        date date PK
        string weightclass PK
        string fighter FK
        int rank
    }

    UFC_FIGHTS {
        string fight_url PK
        date date
        string location
        string f1_name FK
        string f2_name FK
        string f1_result
        string f2_result
        string weight_class
        string method
        int round
        period time
        string time_format
        string referee
        int judging_details
    }

    ULTIMATE_UFC_DATASET {
        date date PK
        string R_fighter FK
        string B_fighter FK
        string Winner
        string weight_class
        string gender
        int no_of_rounds
        bool title_bout
        int R_B_odds_and_ev
        float R_B_physical_cms_lbs
        int R_B_prior_records_streaks
        float R_B_rolling_strike_td_avgs
        int R_B_divisional_ranks
        string finish_and_details
        int finish_round_and_time
        int r_b_method_prop_odds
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
