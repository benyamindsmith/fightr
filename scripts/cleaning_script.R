# Cleaning Scripts
ufc_athletes <- readr::read_csv("data/ufc_athletes.csv", show_col_types = FALSE)
ufc_fights   <- readr::read_csv("data/ufc_fights.csv",   show_col_types = FALSE)
ufcstats_data <- readr::read_csv("data/ufcstats_data.csv", show_col_types = FALSE)
ufc_sig_strikes <- readr::read_csv("data/ufc_sig_strikes_by_round.csv", show_col_types = FALSE)

ufc_athletes<-ufc_athletes|>
  dplyr::mutate(
    Record = trimws(Record),
    Wins = stringr::str_extract(Record, "^(\\d+)-\\d+-\\d+",group=1),
    Losses = stringr::str_extract(Record, "^\\d+-(\\d+)-\\d+",group=1),
    Draws = stringr::str_extract(Record, "^\\d+-\\d+-(\\d+)",group=1),
    `Sig. Str. Defense` = stringr::str_remove(`Sig. Str. Defense`, ' ')|>
      readr::parse_number()*0.01,
    `Takedown Defense` = stringr::str_remove(`Takedown Defense`, ' ')|>
      readr::parse_number()*0.01,
    `Average fight time` = lubridate::ms(stringr::str_sub(`Average fight time`, 1, 5)),
    `Standing Count` = readr::parse_number(Standing),
    `Standing Pct` = stringr::str_extract(Standing, "\\((\\d+)\\s*%\\)", group = 1) |>
      readr::parse_number() * 0.01,

    `Clinch Count` = readr::parse_number(Clinch),
    `Clinch %`= stringr::str_extract(Clinch, "\\((\\d+)\\s*%\\)", group = 1) |>
      readr::parse_number() * 0.01,

    `Ground Count` = readr::parse_number(Ground),
    `Ground %` = stringr::str_extract(Ground, "\\((\\d+)\\s*%\\)", group = 1) |>
      readr::parse_number() * 0.01,
    `Octagon Debut` = stringr::str_remove_all(`Octagon Debut`, "\\.") |>
      lubridate::mdy(),
    `KO/TKO Win` = readr::parse_number(`KO/TKO`),
    `KO/TKO %` = stringr::str_extract(`KO/TKO`, "\\((\\d+)\\s*%\\)", group = 1) |>
      readr::parse_number() * 0.01,

    `DEC Wins` = readr::parse_number(DEC),
    `DEC %` = stringr::str_extract(DEC, "\\((\\d+)\\s*%\\)", group = 1) |>
      readr::parse_number() * 0.01,

    `SUB Wins` = readr::parse_number(SUB),
    `SUB %` = stringr::str_extract(SUB, "\\((\\d+)\\s*%\\)", group = 1) |>
      readr::parse_number() * 0.01
  )|>
  dplyr::select(!c(Record, Standing, Clinch, Ground, `KO/TKO`, DEC, SUB ))|>
  janitor::clean_names()|>
  dplyr::mutate(
    # Combine duplicate columns before cleaning names
    fighting_style = dplyr::coalesce(fighting_style, fighting_style_2),
    leg_reach = dplyr::coalesce(leg_reach, leg_reach_2),
    trains_at = dplyr::coalesce(trains_at, trains_at_2)
  )|>
  dplyr::select(
    -fighting_style_2,
    -leg_reach_2,
    -trains_at_2
  )


ufc_fights <- ufc_fights |>
  dplyr::mutate(
    dplyr::across(
      dplyr::where(is.character),
      \(x) dplyr::na_if(x, "---") |>
        dplyr::na_if("--") |>
        dplyr::na_if("<NA>")
    )
  ) |>
  dplyr::mutate(
    date = lubridate::mdy(date),
    time = lubridate::ms(stringr::str_sub(time, 1, 5))
  ) |>
  janitor::clean_names()

save(ufc_athletes,  file = "data/ufc_athletes.RData")
save(ufc_fights,    file = "data/ufc_fights.RData")
save(ufcstats_data, file = "data/ufcstats_data.RData")
save(ufc_sig_strikes, file="data/ufc_sig_strikes.RData")
