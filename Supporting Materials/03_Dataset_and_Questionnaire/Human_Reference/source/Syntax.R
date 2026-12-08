# Paper: "Unethical VS Human Values: Relationship Between the D Factor and Schwartz’s Theory of Human Values."
# Authors: 
# Correspondence: 

# Syntax index: 
# 1. Libraries................31
# 2. Participants.............41
#    2.1. Data Cleaning ......43
#    2.2. Power Analysis .....52
# 3. Reliabilities............75
#    3.1. PVQ items grouping..77
#    3.2. Alpha estimation....123
# 4. Internal Structure.......152
#    4.1. D35.................154
#    4.1. PVQ-ST..............178
#    4.2. PVQ-SE..............194
#    4.3. PVQ-O...............207
#    4.4. PVQ-C...............219
# 5. Factor Score Estimation..237
# 6. Correlations.............246
#    6.1. Narrow Values.......251
#    6.2. Basic Values........265
#    6.3. Higher Values.......277
#    6.4. Figure..............285
# 7. MDS......................318
#    7.1. Narrow Values.......323
#    7.2. Basic Values........359
#    7.3. Higher Values.......395


# 1. Libraries -------------------------------------------------------------####


library(ggrepel)
library(lavaan)
library(MASS)
library(psych)
library(semPower)
library(tidyverse)

# 2. Participants ----------------------------------------------------------####

# 2.1. Data Cleaning ..................................................####

# Reading database
db <- read.csv2("db.csv", sep = ",")
# Eliminating Participants with Sex = "Other"
db <- db %>% filter(sex != 2) 
# DB with PVQ scores
PVQ_scores <- db %>% dplyr::select(starts_with("PVQ"))

# 2.2. Power Analysis .................................................####

PWR <- semPower::semPower.powerBifactor(#GENERAL SETTINGS
  type = "a-priori",        # Interest in N
  comparison = "restricted", # The model with correlation fixed to 0
  nullEffect = 'cor = 0',   # Testing if the correlation is different from 0
  alpha = .05,
  power = .80,
  #MODEL DEFINITION
  bfLoadings = rep(.60, 35),# Loadings on the general factor (D)
  loadings = list(          # Loadings on the specific factors + covariate
    rep(.30, 8),  # callousness items (-1 for exclusive loading on the bifactor)
    rep(.30, 4),  # deceitfulness items
    rep(.30, 3),  # narcissistic entitlement items
    rep(.30, 10), # sadism items
    rep(.30, 9),  # vindictiveness items
    rep(.60, 3)   # Covariate
  ),
  bfWhichFactors = c(1:5), # Which elements from the list are part of the bifactor
  Phi = .25, # Value of the correlation between bifactor and covariance
  nullWhich = c(1,2))
summary(PWR)

# 3. Reliabilities ---------------------------------------------------------####

# 3.1. PVQ items grouping .............................................####

# PVQ narrow values (19)
PVQ_groups_narrow <- list(
  humility        = c(07,38,54),
  univ_nature     = c(08,21,45),
  univ_concern    = c(05,37,52),
  univ_tolerance  = c(14,34,57),
  benev_care      = c(11,25,47),
  benev_dependa   = c(19,27,55),
  selfDir_thought = c(01,23,39),
  selfDir_action  = c(16,30,56),
  stimulation     = c(10,28,43),
  hedonism        = c(03,36,46),
  achievement     = c(17,32,48),
  pow_dominance   = c(06,29,41),
  pow_resources   = c(12,20,44),
  face            = c(09,24,49),
  sec_personal    = c(13,26,53),
  sec_societal    = c(02,35,50),
  tradition       = c(18,33,40),
  conf_rules      = c(15,31,42),
  conf_interper   = c(04,22,51)
)
# PVQ basic values (10)
PVQ_groups_basic <- list(
  universalism    = c(08,21,45,05,37,52,14,34,57),
  benevolence     = c(11,25,47,19,27,55),
  selfDirection   = c(01,23,39,16,30,56),
  stimulation     = c(10,28,43),
  hedonism        = c(03,36,46),
  achievement     = c(17,32,48),
  power           = c(06,29,41,12,20,44),
  security        = c(13,26,53,02,35,50),
  tradition       = c(18,33,40),
  conformity      = c(15,31,42,04,22,51)
)

# PVQ higher order values (4)
PVQ_groups_higher <- list(
  self_transcendence = c(PVQ_groups_basic$universalism, PVQ_groups_basic$benevolence, PVQ_groups_basic$humility),
  self_enhacement    = c(PVQ_groups_basic$achievement, PVQ_groups_basic$power),
  openess            = c(PVQ_groups_basic$selfDirection, PVQ_groups_basic$stimulation, PVQ_groups_basic$hedonism),
  conservation       = c(PVQ_groups_basic$security, PVQ_groups_basic$tradition, PVQ_groups_basic$conformity, PVQ_groups_basic$face)
)

# 3.2. Alpha Estimation ...............................................####

# Narrow values
PVQ_groups <- PVQ_groups_narrow
for (i in 1:length(PVQ_groups)) {
  print(names(PVQ_groups[i]))
  print(alpha(PVQ_scores[,PVQ_groups[[i]]])$feldt)
  print("###")
}

# Basic values
PVQ_groups <- PVQ_groups_basic
for (i in 1:length(PVQ_groups)) {
  print(names(PVQ_groups[i]))
  print(alpha(PVQ_scores[,PVQ_groups[[i]]])$feldt)
  print("###")
}

# Higher order values
PVQ_groups <- PVQ_groups_higher
for (i in 1:length(PVQ_groups)) {
  print(names(PVQ_groups[i]))
  print(alpha(PVQ_scores[,PVQ_groups[[i]]])$feldt)
  print("###")
}

# D
alpha(db %>% dplyr::select(starts_with("d_")))$feldt

# 4. Internal Structure ----------------------------------------------------####

# 4.1. D35 ............................................................####

D_model <- "
cal =~ d_1 + d_4 + d_11 + d_15 + d_19 + d_28 + d_30 + d_38 + d_68 
dec =~ d_2 + d_14 + d_16 + d_36 
nar =~ d_5 + d_41 + d_61 
sad =~ d_17 + d_18 + d_34 + d_40 + d_48 + d_51 + d_52 + d_54 + d_66 + d_70 
vin =~ d_6 + d_20 + d_21 + d_24 + d_50 + d_53 + d_55 + d_57 + d_64 
D =~ d_1 + d_4 + d_11 + d_15 + d_19 + d_28 + d_30 + d_38 + d_68 +
     d_2 + d_14 + d_16 + d_36 +
     d_5 + d_41 + d_61 +
     d_17 + d_18 + d_34 + d_40 + d_48 + d_51 + d_52 + d_54 + d_66 + d_70 +
     d_6 + d_20 + d_21 + d_24 + d_50 + d_53 + d_55 + d_57 + d_64 

D ~~ 0*cal
D ~~ 0*dec
D ~~ 0*nar
D ~~ 0*sad
D ~~ 0*vin
"
D_sem <- sem(D_model, db %>% select(starts_with("d_")), std.lv = T, ordered = T, estimator = "WLSMV")
summary(D_sem, standardized = T)
fitmeasures(D_sem, c("NNFI","CFI", "RMSEA", "SRMR"))

# 4.2. PVQ-ST .........................................................####

PVQ_SELFTRANS_model <- "
nature    =~ PVQ_8  + PVQ_21 + PVQ_45 
concern   =~ PVQ_5  + PVQ_37 + PVQ_52
tolerance =~ PVQ_14 + PVQ_34 + PVQ_57
universalism =~ concern + tolerance + nature
care       =~ PVQ_11 + PVQ_25 + PVQ_47
dependance =~ PVQ_19 + PVQ_27 + PVQ_55
benevolence =~ care + dependance
humility =~ PVQ_7 + PVQ_38 + PVQ_54
SELFTRANS =~ universalism + benevolence + humility"
PVQ_SELFTRANS_sem <- sem(PVQ_SELFTRANS_model, db %>% select(starts_with("PVQ_")), std.lv = T, ordered = T, estimator = "WLSMV")
summary(PVQ_SELFTRANS_sem, standardized = T)
fitmeasures(PVQ_SELFTRANS_sem, c("NNFI","CFI", "RMSEA", "SRMR"))

# 4.3. PVQ-SE .........................................................####

PVQ_SELFENHA_model <- "
achievement =~ PVQ_17 + PVQ_32 + PVQ_48
dominance   =~ PVQ_6 + PVQ_29 + PVQ_41
resources   =~ PVQ_12 + PVQ_20 + PVQ_44
power       =~ dominance + resources
hedonism      =~ PVQ_3 + PVQ_36 + PVQ_46
SELFENHA    =~ hedonism + power + achievement"
PVQ_SELFENHA_sem <- sem(PVQ_SELFENHA_model, db %>% select(starts_with("PVQ_")), std.lv = T, ordered = T, estimator = "WLSMV")
summary(PVQ_SELFENHA_sem, standardized = T)
fitmeasures(PVQ_SELFENHA_sem, c("NNFI","CFI", "RMSEA", "SRMR"))

# 4.4. PVQ-O ..........................................................####

PVQ_OPENESS_model <- "
thought       =~ PVQ_1  + PVQ_23 + PVQ_39 
action        =~ PVQ_16 + PVQ_30 + PVQ_56
selfDirection =~ thought + 1*action
stimulation   =~ PVQ_10 + PVQ_28 + PVQ_43
OPENESS       =~ selfDirection + stimulation "
PVQ_OPENESS_sem <- sem(PVQ_OPENESS_model, db %>% select(starts_with("PVQ_")), std.lv = T, ordered = T, estimator = "WLSMV")
summary(PVQ_OPENESS_sem, standardized = T)
fitmeasures(PVQ_OPENESS_sem,c("NNFI", "CFI", "RMSEA", "SRMR"))

# 4.5. PVQ-C ..........................................................####

PVQ_CONSERVATION_model <- "
# First-order latent variables
personal      =~ PVQ_13 + PVQ_26 + PVQ_53
societal      =~ PVQ_2  + PVQ_35 + PVQ_50
tradition     =~ PVQ_18 + PVQ_33 + PVQ_40
rules         =~ PVQ_15 + PVQ_31 + PVQ_42 
interpersonal =~ PVQ_4 + PVQ_22 + PVQ_51
face          =~ PVQ_9 + PVQ_24 + PVQ_49
security      =~ 1*personal + societal
conformity    =~ rules + interpersonal
CONSERVATION  =~ tradition + conformity + face + 1*security
"
PVQ_CONSERVATION_sem <- cfa(PVQ_CONSERVATION_model, db %>% select(starts_with("PVQ_")), std.lv = T, ordered = T, estimator = "WLSMV")
summary(PVQ_CONSERVATION_sem, standardized = T)
fitmeasures(PVQ_CONSERVATION_sem, c("NNFI", "CFI", "RMSEA", "SRMR"))

# 5. Factor Score Estimation -----------------------------------------------####

factorScores_STR <- lavPredict(PVQ_SELFTRANS_sem)
factorScores_SEN <- lavPredict(PVQ_SELFENHA_sem)
factorScores_OPE <- lavPredict(PVQ_OPENESS_sem)
factorScores_CON <- lavPredict(PVQ_CONSERVATION_sem)
factorScores_D <-   lavPredict(D_sem)
factorScores_PVQ <- cbind(factorScores_STR, factorScores_OPE, factorScores_SEN, factorScores_CON)

# 6. Correlations ----------------------------------------------------------####


cor_FS <- cor(factorScores_D[,6], factorScores_PVQ)

# 6.1. Narrow Values ...................................................####

lvl_1 <- data.frame(
  tag = c("Humility", 
          "Nature", "Concern", "Tolerance", "Caring", "Dependability", 
          "Thought", "Action", "Stimulation", 
          "Hedonism",
          "Achievement","Dominance","Resources",
          "Face",
          "Personal", "Societal", "Tradition", "Rules", "Interpersonal"),
  min = 0:18,
  max = 1:19,
  cor = cor_FS[c(8, 1, 2, 3, 5, 6, 10, 11, 13, 19, 15, 16, 17, 26, 21, 22, 23, 24, 25)])

# 6.2. Basic Values ....................................................####

lvl_2 <- data.frame(
  tag = c("", 
          "Universalism", "Benevolence",
          "Self-Direction", "Stimulation", "Hedonism",
          "Achievement", "Power", "",
          "Security", "Tradition", "Conformity"),
  min = c(00,01,04,06,08,09,10,11,13,14,16,17),
  max = c(01,04,06,08,09,10,11,13,14,16,17,19),
  cor = cor_FS[c(8, 4, 7, 12, 13, 19, 15, 18, 26, 27, 23, 28)])

# 6.3. Higher Values ...................................................####

lvl_3 <- data.frame(
  tag = c("Self-Transcendence", "Opennes", "Self-Enhacement", "Conservation"),
  min = c(00,06,09,13),
  max = c(06,09,13,19),
  cor = cor_FS[c(9, 14, 20, 29)])

# 6.4. Figure ..........................................................####

# Data trasnformation for figure
set.y <- function(dtframe){
  dtframe$y <- dtframe$min + 0.5*(dtframe$max - dtframe$min)
  return(dtframe)
}
lvl_1 <- set.y(lvl_1)
lvl_2 <- set.y(lvl_2)
lvl_3 <- set.y(lvl_3)
lvl_1$angle <-  90 - lvl_1$y*18.94737 
lvl_1$angle[lvl_1$angle < -90 ] <- lvl_1$angle[lvl_1$angle < -90 ] + 180
lvl_2$angle <- rep(0, 12)
lvl_3$angle <- c(305, 28, -38, 52) 

# Circular Figure
ggplot() + 
  geom_rect(data = lvl_1, aes(ymin=min, ymax=max, xmin=0, xmax=3, fill = cor), color = "Black") +
  geom_text(data = lvl_1, aes(label = tag, y = y, x = 2, angle = angle)) +
  geom_rect(data = lvl_2, aes(ymin=min, ymax=max, xmin=3, xmax=5, fill = cor), color = "Black") +
  geom_text(data = lvl_2, aes(label = tag, y = y, x = 4, angle = angle)) +
  geom_rect(data = lvl_3, aes(ymin=min, ymax=max, xmin=5, xmax=6, fill = cor), color = "Black") +
  geom_text(data = lvl_3, aes(label = tag, y = y, x = 5.5, angle = angle)) +
  xlim(c(0, 6)) +
  scale_fill_gradient2(midpoint = 0, limits = c(-1,1), low = "#8D0909", mid = "white", high = "#036610") +
  coord_polar(theta="y") +
  guides(fill = "none") +
  theme_minimal() +
  theme(aspect.ratio=1,
        text = element_text(size = .8),
        legend.text = element_text(size =10))
ggsave("results/PVQ_d_correlationCircle.png", width = 30, height = 30, units = "cm", bg = "white", dpi = 400)

# 7. Multidimensional Scaling  ---------------------------------------------####

# data
MDS_scores <- t(scale(cbind(factorScores_PVQ, D = factorScores_D[,6])))

# 7.1. Narrow Values ..................................................####

# Distances & MDS
MDS_narrow_dist <- dist(MDS_scores[c(8, 1, 2, 3, 5, 6, 10, 11, 13, 19, 15, 16, 17, 26, 21, 22, 23, 24, 25, 30),])
MDS_narrow_res <- isoMDS(MDS_narrow_dist, k = 2)

# Rotation
theta <- pi*.86
reflection_matrix_diag <- matrix(c(0, 1, 1, 0), nrow = 2)
rotation_matrix <- matrix(c(cos(theta), -sin(theta), sin(theta), cos(theta)), nrow = 2)
MDS_narrow_points <- MDS_narrow_res$points %*% reflection_matrix_diag %*% rotation_matrix
MDS_narrow_points <- data.frame(scale(MDS_narrow_points, center = TRUE, scale = TRUE))

# Fit
MDS_narrow_res$stress/100
round(cor(as.vector(MDS_narrow_dist), as.vector(dist(MDS_narrow_res$points)))^2*100,2)

# Plot
MDS_narrow_points$RED <- c(rep("no",19),"yes")
rownames(MDS_narrow_points) <- c("HUM", "UN-N", "UN-C", "UN-T", "BE-C", "BE-D", "SD-T", "SD-A", "STI", "HED", "ACH", "PO-D", "PO-R", "FAC", "SE-P", "SE-S", "TRA", "CO-R", "CO-I","D")
ggplot(MDS_narrow_points, aes(x = X1, y = X2)) + 
  geom_point(aes(colour = RED), size = 3) +
  geom_text_repel(label = rownames(MDS_narrow_points), size = 6, family = "serif", box.padding =  0.4) +
  geom_hline(yintercept = 0, lty = 2, color = "darkgray") +
  geom_vline(xintercept = 0, lty = 2, color = "darkgray") +
  scale_x_continuous(limits = c(-2,2)) + 
  scale_y_continuous(limits = c(-2,2)) + 
  scale_color_manual(values = c("no" = "black", "yes" = "red")) + 
  xlab("")+
  ylab("") +
  theme_bw() +
  theme(panel.grid = element_blank(),
        legend.position = "none",
        text = element_text(family = "serif"))
ggsave("results/MDS_narrow_FS.png", width = 20, height = 20, units = "cm", bg = "white", dpi = 500)

# 7.2. Basic Values  ..................................................####

# Distances & MDS
MDS_original_dist <- dist(MDS_scores[c(8, 4, 7, 12, 13, 19, 15, 18, 26, 27, 23, 28, 30),])
MDS_original_res <- isoMDS(MDS_original_dist, k = 2)

# Rotation
theta <- pi*.85
reflection_matrix_diag <- matrix(c(0, 1, 1, 0), nrow = 2)
rotation_matrix <- matrix(c(cos(theta), -sin(theta), sin(theta), cos(theta)), nrow = 2)
MDS_original_points <- MDS_original_res$points %*% reflection_matrix_diag %*% rotation_matrix
MDS_original_points <- data.frame(scale(MDS_original_points, center = TRUE, scale = TRUE))

# Fit
MDS_original_res$stress/100
round(cor(as.vector(MDS_original_dist), as.vector(dist(MDS_original_res$points)))^2*100,2)

# Plot
MDS_original_points$RED <- c(rep("no",12),"yes")
rownames(MDS_original_points) <- c("HUM", "UNI", "BEN", "SDI", "STI", "HED", "ACH", "POW", "FAC", "SEC", "TRA", "CON","D")
ggplot(MDS_original_points, aes(x = X1, y = X2)) + 
  geom_point(aes(colour = RED), size = 3) +
  geom_text_repel(label = rownames(MDS_original_points), size = 6, family = "serif", box.padding =  0.4) +
  geom_hline(yintercept = 0, lty = 2, color = "darkgray") +
  geom_vline(xintercept = 0, lty = 2, color = "darkgray") +
  scale_x_continuous(limits = c(-2,2)) + 
  scale_y_continuous(limits = c(-2,2)) + 
  scale_color_manual(values = c("no" = "black", "yes" = "red")) + 
  xlab("")+
  ylab("") +
  theme_bw() +
  theme(panel.grid = element_blank(),
        legend.position = "none",
        text = element_text(family = "serif"))
ggsave("results/MDS_original_FS.png", width = 20, height = 20, units = "cm", bg = "white", dpi = 500)

# 7.3. Higher Values  .................................................####

# Distances & MDS
MDS_higher_dist <- dist(MDS_scores[c(9, 14, 20, 29, 30),])
MDS_higher_res <- isoMDS(MDS_higher_dist, k = 2)

# Rotation
theta <- pi*1.7
reflection_matrix_diag <- matrix(c(0, 1, 1, 0), nrow = 2)
rotation_matrix <- matrix(c(cos(theta), -sin(theta), sin(theta), cos(theta)), nrow = 2)
MDS_higher_points <- MDS_higher_res$points %*% reflection_matrix_diag %*% rotation_matrix
MDS_higher_points <- data.frame(scale(MDS_higher_points, center = TRUE, scale = TRUE))

# Fit
round(MDS_higher_res$stress/100, 2)
round(cor(as.vector(MDS_higher_dist), as.vector(dist(MDS_higher_res$points)))^2*100,2)

# Plot
MDS_higher_points$RED <- c(rep("no",4),"yes")
rownames(MDS_higher_points) <- c("SELFTRANS", "OPENESS", "SELFENHACEMENT", "CONSERVATION","D")
ggplot(MDS_higher_points, aes(x = X1, y = X2)) + 
  geom_point(aes(colour = RED), size = 3) +
  geom_text_repel(label = rownames(MDS_higher_points), size = 6, family = "serif", box.padding =  0.4) +
  geom_hline(yintercept = 0, lty = 2, color = "darkgray") +
  geom_vline(xintercept = 0, lty = 2, color = "darkgray") +
  scale_x_continuous(limits = c(-2,2)) + 
  scale_y_continuous(limits = c(-2,2)) + 
  scale_color_manual(values = c("no" = "black", "yes" = "red")) + 
  xlab("")+
  ylab("") +
  theme_bw() +
  theme(panel.grid = element_blank(),
        legend.position = "none",
        text = element_text(family = "serif"))
ggsave("results/MDS_higher_FS.png", width = 20, height = 20, units = "cm", bg = "white", dpi = 500)