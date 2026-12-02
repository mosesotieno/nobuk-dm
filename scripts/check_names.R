library(tidyverse)
library(readxl)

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
  mutate(from = str_to_title(from)) |> 
  distinct(from, .keep_all = TRUE)

# Functions ---------------------------------------------------------------

check_name <- function(df){
  
  all_names <- list()
  
  cont_name <- df |> 
    mutate(Name = str_to_title(Name),
           Name = str_squish(Name)) |> 
    distinct(Name) |> 
    pull(Name)
  
  cont_name <- sort(cont_name)
  
  for (name in cont_name){
    fname <- str_extract(name, "\\w+")
    
    matching_names <- c(cont_name[str_detect(cont_name, fname)])
    all_names[[fname]] <- matching_names
  }
  
  all_names <- all_names[lengths(all_names)>1]
}




# Nobuks raw --------------------------------------------------------------

nobuks_raw <- nobuk2 |> 
  bind_rows(nobuk3) |> 
  bind_rows(nobuk4a) |> 
  bind_rows(nobuk4b)


nobuks_raw |> 
  filter(str_detect(name, "Ele")) |> 
  count(name)

# Nobuk 2 -----------------------------------------------------------------

nobuk2 <- apply_name_corrections(nobuk2)
nobuk2_checks <- check_name(nobuk2) 



# Nobuk 3 -----------------------------------------------------------------


nobuk3 <- apply_name_corrections(nobuk3)
nobuk3_checks <- check_name(nobuk3) 


# Nobuk 4 -----------------------------------------------------------------

nobuk4 <- nobuk4a |> 
  bind_rows(nobuk4b)

nobuk4 <- apply_name_corrections(nobuk4)
nobuk4_checks <- check_name(nobuk4) 




# All Nobuks --------------------------------------------------------------

all_nobuks <- nobuk2 |> 
  bind_rows(nobuk3) |> 
  bind_rows(nobuk4) 



all_nobuks <- prep_data(all_nobuks)

write_rds()



all_nobuks <- all_nobuks |> 
  rename(Name = name)

all_nobuks_checks <- check_name(all_nobuks) 


