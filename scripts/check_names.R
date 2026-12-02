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


nobuk2 <- apply_name_corrections(nobuk2)
nobuk2_checks <- check_name(nobuk2) 

