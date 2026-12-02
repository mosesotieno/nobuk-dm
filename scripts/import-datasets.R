# Setup ----------------------------------------------------------------------
suppressPackageStartupMessages({
  library(tidyverse)
  library(readxl)
  library(lubridate)
  library(janitor)
  library(jsonlite)
})


apply_name_corrections <- function(df) {
  
  df <- df %>%
    mutate(Name = str_to_title(Name)) |> 
    left_join(
      name_lookup,
      by = c("Name" = "from")) %>%
    mutate(
      Name = ifelse(!is.na(to), to, Name)) %>%
    select(-to)
  df
}


prep_data <- function(df){
  df <- df |> 
    apply_name_corrections() |> 
    mutate(
      Time = as_datetime(Time),
      Time = Time + hours(3),
      date_collected = as.Date(Time),
      Group = str_to_title(Group),
      Phone = str_replace(Phone, "^\\+?254", "0"),
      Name = str_squish(Name),
      Name = str_replace(Name, " [aA]nd ", " & "),
      Name = str_to_title(Name),
      Name = if_else(Name == "Benjamin" & Phone == "0794****91",
                    "Benjamin Owino", Name)
      
      
    ) |> 
    rename(datetime_collected = Time) |> 
    clean_names()
  df
  
}


# Data Preparations -------------------------------------------------------

nobuk4b <- read_xlsx("data/1796103136.158588_nobuk4b.xlsx", 
                     sheet = "Raw Payments")
nobuk4a <- read_xlsx("data/1792399157.996233_nobuk4a.xlsx", 
                     sheet = "Raw Payments")
nobuk3 <- read_xlsx("data/1796044598.221889_nobuk3.xlsx",
                    sheet = "Raw Payments")
nobuk2 <- read_xlsx("data/1796040581.283652_nobuk2.xlsx",
                    sheet = "Raw Payments")

name_lookup <- read_xlsx("data/NAME_MAP.xlsx")

name_lookup <- name_lookup |> 
  mutate(from = str_to_title(from))

write_json(nobuk4b, "json/nobuk4b.json")
write_json(nobuk4a, "json/nobuk4a.json")
write_json(nobuk3, "json/nobuk3.json")
write_json(nobuk2, "json/nobuk2.json")

write_json(name_lookup, "json/name_lookup.json")


name_lookup <- name_lookup |> 
  distinct(from, .keep_all = TRUE)

nobuk4b <- prep_data(nobuk4b)
nobuk4a <- prep_data(nobuk4a)
nobuk3 <- prep_data(nobuk3)
nobuk2 <- prep_data(nobuk2)



# Nobuk 4 -----------------------------------------------------------------

nobuk4a <- nobuk4a |> 
  mutate(category = "Nobuk 4a")


nobuk4b <- nobuk4b |> 
  add_row(name = "Lilian Migango", amount = 900, group = "Stewards Guests") |> 
  add_row(name = "Beatrice Olilo", amount = 5000, group = "Remnants Guests") |> 
  mutate(category = "Miliki Drive")


nobuk4 <- nobuk4a |> 
  bind_rows(nobuk4b) |> 
  mutate(category = factor(category, levels = c("Nobuk 4a", "Miliki Drive")))



nobuk4 |> filter(str_detect(name, "Phani")) |> count(name, phone)


write_rds(nobuk4, "../../../Interesting/Nobuk/data/nobuk.rds")


nobuk4 |> count(category)
