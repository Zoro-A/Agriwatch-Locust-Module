# Passages drafted by Claude in F26-061_source (R* port, 6 Dec 2026)

Compared with the team's `report/F26-061_source.zip`. Each entry is a line of the LaTeX source that is new or
changed; the team's original wording is shown with `-` where a line was replaced. The generated tables in
`results/` and the figures `Figures/ch9_*.pdf` come from `gen_ch9.py` and the project's output files.
Read and approve each passage before submission.

## main.tex (35 changes)

### line 92
```
- Desert locust invasions and in-season crop stress threaten Pakistan's food security, yet both are usually detected only after the damage is visible. AgriWatch is a research prototype that tests whether free satellite and climate data can give earlier warning. The locust module builds an open, leakage-controlled dataset for the Cholistan--Tharparkar desert margin from FAO records and Earth-observation anomalies, and compares neural forecasters with simple baselines over the 2019--2020 upsurge. A rule based on recent sightings remains the strongest predictor of locust presence, while environment-only neural models show provisional promise for the breeding stage. The crop module ranks wheat fields by abnormal development using a stage-aware Isolation Forest on Sentinel-2 time series.
+ Desert locust invasions and in-season crop stress threaten Pakistan's food security, yet both are usually detected only after the damage is visible. AgriWatch is a research prototype that tests whether free satellite and climate data can give earlier warning. The locust module builds an open, leakage-controlled dataset for the Cholistan--Tharparkar desert margin from FAO records and Earth-observation anomalies, and compares neural forecasters with simple baselines over the 2019--2020 upsurge. A rule based on recent sightings beats the plain neural forecasters; only a pre-registered network that learns a correction to that rule beats it, at all three horizons. The crop module ranks wheat fields by abnormal development using a stage-aware Isolation Forest on Sentinel-2 time series.
```

### line 100
```
- The Locust Risk Module takes its labels from historical FAO observation records and its inputs from anomalies in satellite vegetation, soil moisture, temperature and rainfall over the Cholistan--Tharparkar desert margin. A small convolutional LSTM forecasts locust presence 28, 42 and 56 days ahead. It is evaluated on the 2019--2020 upsurge with a rolling-origin design, in which every model uses only the labels that would already have been available at each forecast time.
+ The Locust Risk Module takes its labels from historical FAO observation records and its inputs from anomalies in satellite vegetation, soil moisture, temperature and rainfall over the Cholistan--Tharparkar desert margin. A small convolutional LSTM forecasts locust presence 28, 42 and 56 days ahead. It is evaluated on the 2019--2020 upsurge with a rolling-origin design, in which every model uses only the labels that would already have been available at each forecast time. A rule based on recent sightings proved hard to beat: the plain ConvLSTM did not beat it, whereas a ConvLSTM that learns a correction to it, fixed in a written pre-registration before it was run, did so at all three horizons.
```

### line 126
```
- This document sets out how the problem was formulated for AgriWatch, our Final Year Project at FAST-NUCES Lahore, together with the literature review, proposed methodology, system design and preliminary implementation of this R\&D project. The report covers the introduction, project vision, literature review and related applications, software requirement specifications, proposed approach and methodology, and high-level and low-level design, followed by implementation and test cases (Chapter~\ref{ch:impl}), experimental results and discussion (Chapter~\ref{ch:results}), and conclusion and future work (Chapter~\ref{ch:conclusion}). Both modules, the Locust Risk Module and the Crop Abnormality Screening Module, are covered as one project. Results are reported for the locust module, whose dataset, baselines and neural models were implemented and evaluated in FYP-I. The crop module is reported at the stage it has reached, and its results will be added as they become available.
+ This document sets out how the problem was formulated for AgriWatch, our Final Year Project at FAST-NUCES Lahore, together with the literature review, proposed methodology, system design and preliminary implementation of this R\&D project. The report covers the introduction, project vision, literature review and related applications, software requirement specifications, proposed approach and methodology, and high-level and low-level design, followed by implementation and test cases (Chapter~\ref{ch:impl}), experimental results and discussion (Chapter~\ref{ch:results}), and conclusion and future work (Chapter~\ref{ch:conclusion}). Both modules, the Locust Risk Module and the Crop Abnormality Screening Module, are covered as one project. Results are reported for the locust module, whose dataset, baselines and neural models were implemented and evaluated in FYP-I. The crop module is reported at the stage it has reached; its first label-free results are in Chapter~\ref{ch:results}.
```

### line 228
```
- Coverage in FYP-I, meaning this report, extends to the literature review and requirements, verification of sources, design, and the audit of the data. It also covers construction of the locust dataset, the locust baselines and neural models with the evaluation by rolling origin, an initial locust prototype, and the protocol by which both modules will be evaluated. What remains for FYP-II is the rest of the locust work (strategies for negative examples, and further seeds and models), extraction of the crop module's data with its scoring and evaluation, the dashboard in integrated form, and the final analysis (Section~\ref{sec:fyp2plan}).
+ Coverage in FYP-I, meaning this report, extends to the literature review and requirements, verification of sources, design, and the audit of the data. It also covers construction of the locust dataset, the locust baselines and neural models with the evaluation by rolling origin, an initial locust prototype, and the protocol by which both modules will be evaluated. What remains for FYP-II is the rest of the locust work (strategies for negative examples, lead time and calibration, and a test of R$^*$ on other periods and on the breeding stage), extraction of the crop module's data with its scoring and evaluation, the dashboard in integrated form, and the final analysis (Section~\ref{sec:fyp2plan}).
```

### line 550
```
-   \item[FR-07] The system shall train and evaluate baselines B0--B3, a recent-sightings baseline and the ConvLSTM on frozen time-blocked splits with a per-horizon embargo and by rolling-origin forecasts, using several random seeds (locust module; Analyst).
+   \item[FR-07] The system shall train and evaluate baselines B0--B3, a recent-sightings baseline and the ConvLSTM on frozen time-blocked splits with a per-horizon embargo and by rolling-origin forecasts, with fixed random seeds, several for the main neural models (locust module; Analyst).
```

### line 586
```
-   \item[NFR-03] Stochastic models shall be run with fixed random seeds and, where several seeds are run, reported as mean and standard deviation (the locust neural models use seeds 0, 1 and 2; the crop module plans seeds 42, 52, 62, 72 and 82); software versions and scene identifiers shall be logged (reproducibility).
-   \item[NFR-04] Survey points identify private farms: public outputs shall be aggregated or anonymised; credentials and tokens shall never be stored in the repository (security and privacy).
+   \item[NFR-03] Stochastic models shall be run with fixed random seeds and, where several seeds are run, reported as mean and standard deviation (the locust neural models use seeds 0, 1 and 2, and 0 to 4 for the tuned models; the crop module uses seeds 42, 52, 62, 72 and 82); software versions and scene identifiers shall be logged (reproducibility).
+   \item[NFR-04] Because survey points identify private farms, public outputs shall be aggregated or anonymised; credentials and tokens shall never be stored in the repository (security and privacy).
```

### line 669
```
-  & & 3 & Trains each model with early stopping on validation PR-AUC.\\ \hline
- 4 & Confirms the frozen thresholds. & 5 & Scores every rolling-origin forecast once and stores the metrics.\\ \hline
+  & & 3 & Trains each model with early stopping on PR-AUC over the latest 20\% of training origins.\\ \hline
+ 4 & Confirms the frozen settings. & 5 & Scores every rolling-origin forecast once and stores the metrics.\\ \hline
```

### line 740
```
- Data handling, the audit, the classical baselines, the neural locust models and the Isolation Forest can all be run on a laptop-class computer. The machine used for every locust experiment reported in Chapter~\ref{ch:results} had two CPU cores and no GPU, and on it a single rolling-origin run of the ConvLSTM (eight refits) took about 25 minutes. Storage has to accommodate the manifest and the exported arrays. Those arrays are small, since the reduction is done server-side; data and results together, the whole locust project occupies under 100 MB.
+ Data handling, the audit, the classical baselines, the neural locust models and the Isolation Forest can all be run on a laptop-class computer. The machine used for every locust experiment reported in Chapter~\ref{ch:results} had two CPU cores and no GPU, and on it a single rolling-origin run of the ConvLSTM (eight refits) took about 25 minutes. The 232 runs of the pre-registered follow-up were run on free cloud notebooks with two NVIDIA T4 GPUs (Kaggle), where the 192 short tuning runs took about seven hours. Storage has to accommodate the manifest and the exported arrays. Those arrays are small, since the reduction is done server-side; data and results together, the whole locust project occupies under 100 MB.
```

### line 817
```
- Files, each with a sidecar description, hold the array data (the anomaly cube of shape time $\times$ channel $\times$ 28 $\times$ 24, its mask, and the label tensors), which DATASET\_VERSION references.
+ Files, each with a sidecar description, hold the array data (the anomaly cube of shape time $\times$ channel $\times$ 28 $\times$ 24, its mask, and the label tensors), which DATASET\_VERSION references; Table~\ref{tab:dd} lists the fields of the manifest.
```

### line 874
```
- R4 & Too few independent training sequences for a deep model & Medium (materialised) & Small network, early stopping, strong baselines and several seeds; the ConvLSTM did not beat persistence and this is reported (Chapter~\ref{ch:results})\\ \hline
+ R4 & Too few independent training sequences for a deep model & Medium (materialised) & Small network, early stopping, strong baselines and several seeds; the plain ConvLSTM did not beat persistence and this is reported; only the pre-registered persistence-residual model did (Chapter~\ref{ch:results})\\ \hline
```

### line 895
```
- A single idea underlies both modules. A place, or a field, is judged against what its season would lead one to expect, and any departure from that expectation is flagged. Beyond that point the two diverge, since the problems themselves are unlike. Locust risk asks for a forecast and offers only sparse positive labels, a setting suited to a supervised spatiotemporal model. For wheat, by contrast, there are no health labels at all, and the question is one of similarity, so an unsupervised anomaly scorer is the appropriate tool. Imposing a common architecture on the two would serve neither of them well. The contrast is set out in Table~\ref{tab:modules}, and Figure~\ref{tab:modules} presents the framework as a whole.
+ A single idea underlies both modules. A place, or a field, is judged against what its season would lead one to expect, and any departure from that expectation is flagged. Beyond that point the two diverge, since the problems themselves are unlike. Locust risk asks for a forecast and offers only sparse positive labels, a setting suited to a supervised spatiotemporal model. For wheat, by contrast, there are no health labels at all, and the question is one of similarity, so an unsupervised anomaly scorer is the appropriate tool. Imposing a common architecture on the two would serve neither of them well. The contrast is set out in Table~\ref{tab:modules}, and Figure~\ref{fig:framework} presents the framework as a whole.
```

### line 959
```
+ Locust models after the mid-term evaluation & ConvLSTM and per-cell LSTM only $\rightarrow$ ConvGRU, small U-Net and persistence-residual ConvLSTM added, with settings tuned on 2015--2016, all under a written pre-registration & No neural model had beaten the persistence rule; fixing the models, the tuning grid and the decision rule before running them prevents trying models until one wins by chance (Section~\ref{sec:locust_prereg}).\\ \hline
```

### line 967
```
- The region comprises the desert-margin zones of Cholistan (Bahawalpur, Bahawalnagar, Rahim Yar Khan) and Tharparkar. For modelling purposes it is expressed as a bounding box, 24--31$^\circ$ N and 68--74$^\circ$ E, cut into square cells of 0.25$^\circ$ in WGS84, giving 28 rows $\times$ 24 columns $=$ 672 cells, each of them roughly 28 km $\times$ 25 km, or about 690 km2. Water, together with any cell lying outside the study ecoregion, is kept out of the loss by a static region mask. Selection is by coordinates (Table~5.$^2$), and the box extends into Indian Rajasthan, so records from India that fall inside it receive the same labelling as Pakistani ones. Of the 10,364 positive cell-date rows retrieved (Section~\ref{sec:multiyear}), 6,986 are Indian and 3,378 are Pakistani. References to the locust module should accordingly be understood as references to this box, rather than to the territory of Pakistan. A time step of 16 days is used, in line with the MODIS vegetation composites.
+ The region comprises the desert-margin zones of Cholistan (Bahawalpur, Bahawalnagar, Rahim Yar Khan) and Tharparkar. For modelling purposes it is expressed as a bounding box, 24--31$^\circ$ N and 68--74$^\circ$ E, cut into cells of 0.25$^\circ\times$0.25$^\circ$ in WGS84, giving 28 rows $\times$ 24 columns $=$ 672 cells, each of them roughly 28 km $\times$ 25 km, or about 690 km2. Water, together with any cell lying outside the study ecoregion, is kept out of the loss by a static region mask. Selection is by coordinates (Table~5.$^2$), and the box extends into Indian Rajasthan, so records from India that fall inside it receive the same labelling as Pakistani ones. Of the 10,364 positive cell-date rows retrieved (Section~\ref{sec:multiyear}), 6,986 are Indian and 3,378 are Pakistani. References to the locust module should accordingly be understood as references to this box, rather than to the territory of Pakistan. A time step of 16 days is used, in line with the MODIS vegetation composites.
```

### line 976
```
- At its core the prototype is an audit of the FAO observation files, designed to be reproducible. Building it meant following the access path as it actually presented itself, and that path was indirect. Searching for datasets on the Locust Hub site itself yielded no data layers, while release of the complete historical archive is by request form. The team submitted that form in September 2026, although events later made it unnecessary (Section~\ref{sec:multiyear}). The files examined below came instead from a separate open catalogue~\cite{fao_catalog}, which makes the observation data available under a CC BY 4.0 licence. From it were taken four extracts by life stage, covering adults, hoppers, bands and swarms, together with the ``global'' default download. The parameterised query behind those downloads is also published by the catalogue. It draws records from a master view, filtered by category, either all categories or a single one, and by period, for which the choices are last week, current month, last month, last three months, last six months, last year, or all. The last three months is what the default download represents. An SQL query against the same master view can be submitted to the same endpoint, and doing so produced the entire 2004--2026 history (Section~\ref{sec:multiyear}). The Locust Hub request therefore no longer sits on the critical path.
+ At its core the data-audit tool is a reproducible check of the FAO observation files. Building it meant following the access path as it actually presented itself, and that path was indirect. Searching for datasets on the Locust Hub site itself yielded no data layers, while release of the complete historical archive is by request form. The team submitted that form in September 2026, although events later made it unnecessary (Section~\ref{sec:multiyear}). The files examined below came instead from a separate open catalogue~\cite{fao_catalog}, which makes the observation data available under a CC BY 4.0 licence. From it were taken four extracts by life stage, covering adults, hoppers, bands and swarms, together with the ``global'' default download. The parameterised query behind those downloads is also published by the catalogue. It draws records from a master view, filtered by category, either all categories or a single one, and by period, for which the choices are last week, current month, last month, last three months, last six months, last year, or all. The last three months is what the default download represents. An SQL query against the same master view can be submitted to the same endpoint, and doing so produced the entire 2004--2026 history (Section~\ref{sec:multiyear}). The Locust Hub request therefore no longer sits on the critical path.
```

### line 1178
```
- At one end of the range sits a rule with no fitted parameters; at the other, the ConvLSTM. This subsection works through the baseline ladder and the ConvLSTM, then turns to the input variants, the loss and the configuration used for training.
+ At one end of the range sits a rule with no fitted parameters; at the other, the ConvLSTM and the three models of the pre-registered follow-up. This subsection works through the baseline ladder, the ConvLSTM and the follow-up models, then turns to the input variants, the loss and the configuration used for training.
```

### line 1181
```
- Complexity rises step by step along the ladder, each model testing whether the next step up earns its place (Table~\ref{tab:ladder}). Every model on the ladder has been implemented and evaluated (Chapters~\ref{ch:impl} and \ref{ch:results}). Coordinates are never supplied as features, leaving B0 as the sole model that carries a static spatial prior.
+ Complexity rises step by step along the ladder, each model testing whether the next step up earns its place (Table~\ref{tab:ladder}). Every model on the ladder has been implemented and evaluated (Chapters~\ref{ch:impl} and \ref{ch:results}); G, U and R were added after the mid-term evaluation under the pre-registration of Section~\ref{sec:locust_prereg}. Coordinates are never supplied as features, leaving B0 as the sole model that carries a static spatial prior.
```

### line 1197
```
+ G & ConvGRU \cite{shi2017} & As M with the LSTM cell replaced by a gated recurrent unit (update and reset gates, no separate cell state) & Both\\ \hline
+ U & Small U-Net & The 12 steps stacked as channels; convolutional encoder (32, 64, 128 channels) and decoder with skip connections; no recurrence & Both\\ \hline
+ R & Persistence-residual ConvLSTM & The persistence map P plus a correction learned by a ConvLSTM, Eq.~(\ref{eq:residual}) & Both, with past records\\ \hline
```

### line 1222
```
+ \subsubsection{Follow-Up Models}\label{sec:locust_newmodels}
+ Three further models were defined after the mid-term evaluation and before any of them was trained (Section~\ref{sec:locust_prereg}). The ConvGRU (G) keeps the architecture of M but uses gated recurrent units, which have fewer parameters, as in the convolutional recurrent benchmark of \cite{shi2017}. The small U-Net (U) removes the recurrence: the 12 input steps are stacked as $12\times11=132$ channels and passed through two $3\times3$ convolution blocks with batch normalisation at 32, 64 and 128 channels, with $2\times2$ max-pooling between them ($28\times24\to14\times12\to7\times6$), and a decoder with bilinear upsampling and skip connections returns to full resolution before three $1\times1$ heads. The persistence-residual ConvLSTM (R) starts from the persistence rule instead of learning it. With $P$ the persistence map computed from the same 12-step sightings window (Section~\ref{sec:locust_models}), its forecast for horizon $h$ is
+ \begin{equation}\label{eq:residual}
+ p_h = \sigma\big(a_h\,\mathrm{logit}(\mathrm{clip}(P, 0.02, 0.98)) + b_h + \Delta_h\big),
+ \end{equation}
+ where $a_h$ and $b_h$ are two learned numbers per horizon, initialised to 1 and 0, and $\Delta_h$ is the output of a ConvLSTM with the architecture of M whose heads are initialised to zero. Before training, R is therefore exactly a calibrated persistence rule, and training can only add corrections to it. $P$ is computed from information that the sightings variant of M already receives, so R sees no extra data; it is given the result of the rule rather than having to discover it. With the settings of Table~\ref{tab:locust_cfg}, G has 203{,}523 parameters, U 510{,}051 and R 271{,}305; with the tuned settings of Section~\ref{sec:locust_prereg} (64 and 128 channels), R$^*$ and M$^*$ have about $1.06\times10^6$ parameters and G$^*$ about $7.9\times10^5$.
```

### line 1242
```
- In this expression $w_+$ is set by the training set itself, as the ratio of negative to positive known cells.
+ In this expression $w_+$ is set by the training set itself, as the ratio of negative to positive known cells. The tuning of Section~\ref{sec:locust_prereg} also tried a focal version of the same loss \cite{lin2017focal}, in which each known cell is weighted by $(1-p_t)^2$, with $p_t$ the predicted probability of its true label, so that cells that are already predicted well contribute less.
```

### line 1245
```
- The settings applied to the neural models in every reported run are listed in Table~\ref{tab:locust_cfg}. They were settled before the rolling-origin runs began and were not adjusted in light of the results those runs produced. The earlier deliverable had planned something more demanding: Adam with learning rate $10^{-3}$, up to 100 epochs, patience 10, random spatial crops and five seeds. Epochs, patience and seeds were all cut back, and spatial crops were dropped, so that the eight refits in each run could be completed in the CPU time available.
+ The settings applied to the neural models in the first runs and in Wave B of the follow-up are listed in Table~\ref{tab:locust_cfg}. They were settled before the rolling-origin runs began and were not adjusted in light of the results those runs produced; the tuned settings of Wave C were chosen on an earlier development period (Section~\ref{sec:locust_prereg}). The earlier deliverable had planned something more demanding: Adam with learning rate $10^{-3}$, up to 100 epochs, patience 10, random spatial crops and five seeds. Epochs, patience and seeds were all cut back, and spatial crops were dropped, so that the eight refits in each run could be completed in the CPU time available.
```

### line 1258
```
- Seeds & Seeds 0, 1 and 2 for the main ConvLSTM configuration; one seed (0) for the other neural runs\\ \hline
+ Seeds & First runs: seeds 0, 1 and 2 for the ConvLSTM with sightings and month, seed 0 for the other neural runs. Follow-up: seeds 0, 1 and 2 for every model of Waves A and B, seeds 0 to 4 for the tuned models of Wave C\\ \hline
+ Hardware & First runs on two CPU cores; follow-up runs on two NVIDIA T4 GPUs, two runs per GPU\\ \hline
```

### line 1265
```
- Origins fall every 16 days. For 2008--2019 that yields only about 275 training origins per horizon, alongside 45 rolling-evaluation origins, and neighbouring origins are highly correlated with one another. For a deep model this is a small sample. The design answers it in several ways at once: the network is kept small, early stopping is applied, spatial crops are used, and the baselines -- B2, B3 and the persistence rule -- are strong. A rule is also stated in advance: should the ConvLSTM fail to beat them, the failure will be reported as it stands.
+ Origins fall every 16 days. For 2008--2019 that yields only about 275 training origins per horizon, alongside 45 rolling-evaluation origins, and neighbouring origins are highly correlated with one another. For a deep model this is a small sample. The design answers it in several ways at once: the network is kept small, early stopping is applied, and the baselines -- B2, B3 and the persistence rule -- are strong. A rule is also stated in advance: should the ConvLSTM fail to beat them, the failure will be reported as it stands.
```

### line 1298
```
- No PR-AUC is interpreted on its own. Each is read against the prevalence of positives among known cells, since prevalence is exactly what a random ranking scores. Lift is PR-AUC divided by prevalence, and a lift of 1 indicates no skill at all. Uncertainty comes from a block bootstrap that resamples whole forecast origins, using 500 resamples. Only about two years of evaluation data are available, so the intervals are wide; they are reported as such. Before any ConvLSTM result existed, a success criterion was fixed. Under it, the ConvLSTM counts as showing an advantage only if, for at least two of the three horizons, its rolling-origin PR-AUC exceeds both the persistence baseline and the better of B2 and B3 by more than the bootstrap interval. Failing that, the report states that no advantage was demonstrated. Persistence entered the criterion after the baseline results below had been seen but before any ConvLSTM result existed. Figures from~\cite{yusuf2024} (F1 = 81.53\%) appear as a reference point only. They are never treated as a head-to-head comparison, coming as they do from African data and a different label construction.
+ No PR-AUC is interpreted on its own. Each is read against the prevalence of positives among known cells, since prevalence is exactly what a random ranking scores. Lift is PR-AUC divided by prevalence, and a lift of 1 indicates no skill at all. Uncertainty comes from a block bootstrap that resamples whole forecast origins, using 500 resamples. Only about two years of evaluation data are available, so the intervals are wide; they are reported as such. Before any ConvLSTM result existed, a success criterion was fixed. Under it, the ConvLSTM counts as showing an advantage only if, for at least two of the three horizons, its rolling-origin PR-AUC exceeds both the persistence baseline and the better of B2 and B3 by more than the bootstrap interval. Failing that, the report states that no advantage was demonstrated. Persistence entered the criterion after the baseline results below had been seen but before any ConvLSTM result existed. Figures from~\cite{yusuf2024} (F1 = 81.53\%) appear as a reference point only. They are never treated as a head-to-head comparison, coming as they do from African data and a different label construction. The models added after the mid-term evaluation are judged by the decision rule of Section~\ref{sec:locust_prereg}, which was written before they were run; both criteria are applied in Section~\ref{sec:res_assess}.
+ \subsection{Pre-Registered Follow-Up}\label{sec:locust_prereg}
+ At the mid-term evaluation no neural model had beaten the persistence rule. To avoid trying models until one happened to win, the follow-up was written down and committed to the project's version history before any of its runs: the models and their settings on 3 November 2026, and the tuning grid, the development period and the selection rule on 4 November 2026. The document may be changed after results are seen only to fix a bug, which must be recorded with its date; no such change was needed.
+ \subsubsection{Runs}
+ Wave A completes the design of the first runs: three seeds of the per-cell LSTM and of the ConvLSTM with sightings and month for both targets. Wave B runs G, U and R (Section~\ref{sec:locust_newmodels}) with the settings of Table~\ref{tab:locust_cfg} and three seeds each, for both targets. Wave C asks whether better settings help: R, M and G are each run with the 32 configurations of Table~\ref{tab:locust_grid} and two seeds on a development period, the best configuration of each model is chosen and committed, and the three chosen configurations (R$^*$, M$^*$ and G$^*$) are then run once on 2019--2020 with five seeds, on the any-stage target only. U was not tuned, because it was the weakest model of Wave B, and the breeding-stage target was not tuned, because it has almost no positives before 2019. R was included in Wave C because it was the best model of Wave B on 2019--2020, so the final test of R$^*$ is not fully independent of that period; the pre-registration says so.
+ \subsubsection{Decision Rule}
+ For each model the PR-AUC is reported as the mean and standard deviation over its seeds and for the seed ensemble, the forecast obtained by averaging the risk maps of all its seeds. A model beats persistence at a horizon only if its seed mean is above that of persistence and its seed ensemble beats persistence in a paired block bootstrap: 1{,}000 resamples of whole forecast origins, the same resamples for both forecasts, with the one-sided $p$-value of the hypothesis that the ensemble is not better corrected by the method of Holm over every comparison of the family and required to be below 0.05. The family has 21 comparisons: M, G, U, R, M$^*$, G$^*$ and R$^*$ at three horizons. A model beats persistence overall only if it does so at two or more horizons; anything else is reported as not better than persistence. The paired test fits the question better than a comparison of separate intervals, because both forecasts are scored on the same origins, so variation that affects both, such as an unusual season, cancels out. The breeding-stage target is reported descriptively only, and the alert-area and Brier scores are reported but do not enter the decision.
+ \subsubsection{Tuning on a Development Period}
+ The development period consists of the forecast origins whose target windows lie in 2015--2016, scored with the rolling-origin protocol of Section~\ref{sec:locust_split}: refits every six origins, training labels from 2008 that had ended by each cut-off, so that no label from 2017 or later is used. The 2015--2016 period holds about 750 positive cells, whereas 2017--2018 holds only about 40. The score of a configuration is its PR-AUC averaged over the three horizons and then over its two seeds; the highest score wins, and a configuration within 0.001 of it with fewer parameters is preferred. Table~\ref{tab:locust_grid} gives the grid; every configuration was run, none was stopped early on its score.
+ \begingroup\setstretch{1.0}\normalsize
+ \begin{table}[htbp]
+ \centering
+ \caption[Wave C tuning grid]{Wave C tuning grid: five factors with two levels each, 32 configurations per model}\label{tab:locust_grid}
+ \begin{tabular}{|L{3.2cm}|L{5.4cm}|L{5.4cm}|}
+ \hline Factor & Level 1 & Level 2\\ \hline
+ Width & 32 and 64 channels (as Table~\ref{tab:locust_cfg}) & 64 and 128 channels\\ \hline
+ Depth & Two recurrent layers & Three layers (the last width repeated)\\ \hline
+ Training length & 30 epochs for the first refit, 12 for later refits, patience 6 & 60 and 24 epochs, patience 10\\ \hline
+ Learning rate & $2\times10^{-3}$ & $5\times10^{-4}$\\ \hline
+ Loss & Masked, positive-weighted cross-entropy, Eq.~(\ref{eq:loss}) & The same with the focal factor $(1-p_t)^2$\\ \hline
+ \end{tabular}
+ \end{table}
+ \endgroup
```

### line 1458
```
- Experiments, reporting rules and threats to validity are all fixed in advance in this section. The intention is that the results should not be able to shape the evaluation after the fact. Of the locust experiments, E1, E2, E4 and E5 were run in FYP-I (Chapter~\ref{ch:results}); the rest are scheduled for FYP-II (Chapter~\ref{ch:conclusion}).
+ Experiments, reporting rules and threats to validity are all fixed in advance in this section. The intention is that the results should not be able to shape the evaluation after the fact. Of the locust experiments, E1, E2, E4 and E5 were run in FYP-I (Chapter~\ref{ch:results}), E2 including the pre-registered follow-up of Section~\ref{sec:locust_prereg}; the rest are scheduled for FYP-II (Chapter~\ref{ch:conclusion}).
```

### line 1466
```
-   \item Before the 2019--2020 upsurge, positives are rare. Rolling-origin evaluation shows the environment-only models failing to beat a random ranking clearly, a rule based on recent sightings beating it, and neither the per-cell LSTM nor the ConvLSTM beating that rule.
+   \item Before the 2019--2020 upsurge, positives are rare. Rolling-origin evaluation shows the environment-only models failing to beat a random ranking clearly, a rule based on recent sightings beating it, and no plain network beating that rule; only the pre-registered persistence-residual ConvLSTM (R$^*$) beats it.
```

### line 1481
```
- E2 & Does the ConvLSTM beat the baselines? (RQ1) & ConvLSTM vs.\ persistence, B2 and B3 under rolling-origin forecasts; environment-only input (one seed) and sightings-and-month input (three seeds). Done; further seeds in FYP-II & PR-AUC with block-bootstrap interval\\ \hline
+ E2 & Does the ConvLSTM beat the baselines? (RQ1) & ConvLSTM vs.\ persistence, B2 and B3 under rolling-origin forecasts; environment-only input (one seed) and sightings-and-month input (three seeds). Pre-registered follow-up: G, U and R with three seeds; R, M and G tuned on 2015--2016 and tested with five seeds. Done & PR-AUC with block-bootstrap interval; paired bootstrap against persistence (Holm)\\ \hline
```

### line 1483
```
- E4 & Does the target definition matter? & Any-stage target (primary) vs.\ breeding-stage target (secondary). Done for the baselines and for one seed of the neural models & PR-AUC per horizon\\ \hline
+ E4 & Does the target definition matter? & Any-stage target (primary) vs.\ breeding-stage target (secondary). Done for the baselines, for one seed of the environment-only neural models and for three seeds of the neural models with sightings and month & PR-AUC per horizon\\ \hline
```

### line 1493
```
- Block-bootstrap intervals accompany all reported results. Where several seeds have been run, the mean and standard deviation over seeds are given as well, and the number of seeds is stated with every result. Once all choices have been frozen, the test set is evaluated once. Negative and null results receive the same prominence as positive ones, and each claim is labelled with its evidence tier (Section~\ref{sec:crop_data}). It was for this reason that the success criterion for the ConvLSTM (Section~\ref{sec:locust_eval}) was fixed before any ConvLSTM result existed. Its single change -- the addition of persistence as a comparator -- is stated there.
+ Block-bootstrap intervals accompany all reported results. Where several seeds have been run, the mean and standard deviation over seeds are given as well, and the number of seeds is stated with every result. Once all choices have been frozen, the test set is evaluated once. Negative and null results receive the same prominence as positive ones, and each claim is labelled with its evidence tier (Section~\ref{sec:crop_data}). It was for this reason that the success criterion for the ConvLSTM (Section~\ref{sec:locust_eval}) was fixed before any ConvLSTM result existed. Its single change -- the addition of persistence as a comparator -- is stated there. For the same reason the follow-up models were pre-registered with their own decision rule before they were run (Section~\ref{sec:locust_prereg}).
```

### line 1517
```
- O2 & Baselines and ConvLSTM & Implemented: B0--B3, persistence, sightings models and the ConvLSTM (Chapter~\ref{ch:impl})\\ \hline
- O3 & Rolling-origin 2019--2020 evaluation & Run for all locust models (Chapter~\ref{ch:results}); the negative-example comparison remains\\ \hline
+ O2 & Baselines and ConvLSTM & Implemented: B0--B3, persistence, sightings models, the ConvLSTM and the pre-registered ConvGRU, U-Net and persistence-residual ConvLSTM (Chapter~\ref{ch:impl})\\ \hline
+ O3 & Rolling-origin 2019--2020 evaluation & Run for all locust models, with three or five seeds for the neural models, and the pre-registered rule applied (Chapter~\ref{ch:results}); the negative-example comparison remains\\ \hline
```

### line 1522
```
- O7 & Dashboard and lead-time comparison & Locust prototype implemented (Section~\ref{sec:impl_proto}); integrated dashboard and lead-time comparison in FYP-II\\ \hline
+ O7 & Dashboard and lead-time comparison & Locust web prototype implemented with R$^*$ (Section~\ref{sec:impl_proto}); integrated dashboard and lead-time comparison in FYP-II\\ \hline
```

### line 1534
```
-   \item Honest baselines come first, because chance is not beaten by the environment-only baselines. A parameter-free persistence rule does beat it, and the neural models do not beat that rule. Had the baseline ladder and the rolling-origin protocol not been in place, a ConvLSTM score would have been easy to over-interpret.
-   \item Compute is limited, since on two CPU cores a single rolling-origin run of a neural model takes tens of minutes. Runs were therefore made resumable from checkpoints, and seeds were kept to three for the main configuration.
+   \item Honest baselines come first, because chance is not beaten by the environment-only baselines. A parameter-free persistence rule does beat it, and the plain neural models do not beat that rule. Had the baseline ladder and the rolling-origin protocol not been in place, a ConvLSTM score would have been easy to over-interpret.
+   \item Deciding before looking matters. Writing the follow-up models, the tuning grid and the decision rule down before running them turned a search for a winning model into a test with a defined answer, and showed that tuning can mislead: the tuned ConvLSTM and ConvGRU looked better on 2015--2016 and were not better on 2019--2020.
+   \item Compute is limited, since on two CPU cores a single rolling-origin run of a neural model takes tens of minutes. Runs were therefore made resumable from checkpoints, and the follow-up, 232 runs in all, was moved to free cloud GPUs (two NVIDIA T4), where an interrupted session resumes from the saved checkpoints.
```

### line 1540
```
- Two modules have been specified in this chapter. They share a common principle but use distinct models. A supervised forecaster, trained on the masked-label dataset we construct and evaluated on a real invasion through rolling-origin forecasts, forms the locust module. The crop module is an unsupervised Isolation Forest with peer normalisation, and its Normal/Abnormal output is claimed only after local calibration. Claims are kept matched to the evidence by three devices: the record of design changes made during FYP-I, the evidence tiers, and the explicit success criteria. How these pipelines are organised as a system is the subject of Chapter~\ref{ch:design}.
+ Two modules have been specified in this chapter. They share a common principle but use distinct models. A supervised forecaster, trained on the masked-label dataset we construct and evaluated on a real invasion through rolling-origin forecasts, forms the locust module; the models added after the mid-term evaluation were pre-registered together with the rule that judges them. The crop module is an unsupervised Isolation Forest with peer normalisation, and its Normal/Abnormal output is claimed only after local calibration. Claims are kept matched to the evidence by three devices: the record of design changes made during FYP-I, the evidence tiers, and the explicit success criteria. How these pipelines are organised as a system is the subject of Chapter~\ref{ch:design}.
```

### line 1718
```
- The experiment configuration that FYP-II will version and copy into every results folder (initial values; changed only on validation evidence):
+ The experiment configuration as first planned is given below. The neural-model settings were later reduced to fit the available compute; the values used in the reported runs are in Table~\ref{tab:locust_cfg}, and the tuned values in Table~\ref{tab:locust_grid}.
```

### line 1763
```
- This appendix lists the code referred to in Chapter~\ref{ch:impl}. The first listing is the query sent to the FAO data catalogue for survey-confirmed absences before 2019 (Section~\ref{sec:impl_fao}); the queries for other periods and for positives differ only in the category condition, the period, the life-stage category and the sum of the treated area.
+ This appendix lists the code referred to in Chapters~\ref{ch:method} and \ref{ch:impl}. The first listing is the query sent to the FAO data catalogue for survey-confirmed absences before 2019 (Section~\ref{sec:impl_fao}); the queries for other periods and for positives differ only in the category condition, the period, the life-stage category and the sum of the treated area.
```

### line 1795
```
+ The third listing is the persistence-residual ConvLSTM of the pre-registered follow-up (Section~\ref{sec:locust_newmodels}). The last input channel holds the persistence map; the ConvLSTM sees the other channels, and its heads start at zero, so that before training the model returns calibrated persistence.
+ \begingroup\small
+ \begin{lstlisting}[language=Python,basicstyle=\ttfamily\footnotesize,breaklines=true,frame=single,keywordstyle=\color{black},showstringspaces=false,xleftmargin=4pt,xrightmargin=4pt]
+ class ResidualConvLSTMNet(nn.Module):
+     def __init__(self, c_in=12, hidden=(32, 64), dropout=0.0):
+         super().__init__()
+         self.body = ConvLSTMNet(c_in - 1, hidden, dropout)
+         nn.init.zeros_(self.body.head.weight); nn.init.zeros_(self.body.head.bias)
+         self.a = nn.Parameter(torch.ones(3))     # one scale per horizon
+         self.b = nn.Parameter(torch.zeros(3))    # one offset per horizon
+     def forward(self, x):            # x[:, :, -1] is the persistence map P
+         p = x[:, -1, -1].clamp(0.02, 0.98)
+         base = self.a[None, :, None, None] * torch.logit(p)[:, None] + self.b[None, :, None, None]
+         return base + self.body(x[:, :, :-1].contiguous())
+ \end{lstlisting}
+ \endgroup
```

## ch7.tex (25 changes)

### line 3
```
- What was built for AgriWatch in FYP-I is set out in this chapter, together with the tests applied to it. For the Locust Risk Module, the work runs from end to end. Data acquisition, the anomaly cube and the label builder are all in place, as are the baselines, the neural models, the harness for rolling-origin evaluation and a prototype application. The position is different for the Crop Abnormality Screening Module, described in Section~\ref{sec:impl_crop}. Only evidence tier 1 has been implemented there, and anything dependent on verified labels remains outstanding. Chapters~\ref{ch:method} and \ref{ch:design} give the design from which this implementation was taken.
+ What was built for AgriWatch in FYP-I is set out in this chapter, together with the tests applied to it. For the Locust Risk Module, the work runs from end to end. Data acquisition, the anomaly cube and the label builder are all in place, as are the baselines, the neural models including those of the pre-registered follow-up, the harness for rolling-origin evaluation with the decision rule, and a prototype web application. The position is different for the Crop Abnormality Screening Module, described in Section~\ref{sec:impl_crop}. Only evidence tier 1 has been implemented there, and anything dependent on verified labels remains outstanding. Chapters~\ref{ch:method} and \ref{ch:design} give the design from which this implementation was taken.
```

### line 6
```
- Python 3 is the language of the locust module. The code is divided among a small set of importable modules, each driven by a thin command-line script. NumPy, pandas and SciPy handle the data. For the classical baselines the implementation draws on scikit-learn~\cite{pedregosa2011} and LightGBM, while PyTorch supports the neural models, matplotlib produces the figures and pytest runs the tests. Reduction of the satellite and climate inputs to the study grid is performed by a script in the GEE Code Editor~\cite{gorelick2017}. No GPU was available for the experiments reported in Chapter~\ref{ch:results}; a computer with two CPU cores was used throughout. The source files are listed in Table~\ref{tab:impl_files}, alongside the part of the design that each one implements.
+ Python 3 is the language of the locust module. The code is divided among a small set of importable modules, each driven by a thin command-line script. NumPy, pandas and SciPy handle the data. For the classical baselines the implementation draws on scikit-learn~\cite{pedregosa2011} and LightGBM, while PyTorch supports the neural models, matplotlib produces the figures and pytest runs the tests. Reduction of the satellite and climate inputs to the study grid is performed by a script in the GEE Code Editor~\cite{gorelick2017}. The first runs reported in Chapter~\ref{ch:results} were made on a computer with two CPU cores and no GPU. The pre-registered follow-up (232 runs) was run on Kaggle's free notebooks with two NVIDIA T4 GPUs (Python 3.13, PyTorch 2.11 with CUDA), four runs at a time; the prototype's front end uses React and the Vite build tool. The source files are listed in Table~\ref{tab:impl_files}, alongside the part of the design that each one implements.
```

### line 24
```
- \texttt{nn\_\allowbreak{}models.py} & ConvLSTM (M), per-cell LSTM (B3), input variants, masked loss, training with early stopping & FR-07\\ \hline
- \texttt{metrics.py} & PR-AUC on known cells, spatially tolerant metrics, recall at alert area, F1, Brier score, block bootstrap & FR-16\\ \hline
+ \texttt{nn\_\allowbreak{}models.py} & ConvLSTM (M), per-cell LSTM (B3), ConvGRU (G), small U-Net (U), persistence-residual ConvLSTM (R), input variants, masked and focal losses, training with early stopping on CPU or GPU & FR-07\\ \hline
+ \texttt{metrics.py} & PR-AUC on known cells, spatially tolerant metrics, recall at alert area, F1, Brier score, block bootstrap, paired bootstrap and Holm correction & FR-16\\ \hline
```

### line 29
```
- \texttt{prototype/\allowbreak{}} & Web application, static dashboard and model export (Section~\ref{sec:impl_proto}) & FR-08, FR-17\\ \hline
+ \texttt{tuning.py}, \texttt{select\_\allowbreak{}configs.py} & Wave C: development period, the 32-configuration grid, run names; selection of one configuration per model from the development runs only & FR-07, FR-16\\ \hline
+ \texttt{run\_\allowbreak{}jobs.py}, \texttt{kaggle/\allowbreak{}} & The pre-registered jobs of each wave, run in parallel on every available GPU; packaging and launch on Kaggle; resumption of an interrupted session & FR-07, NFR-02\\ \hline
+ \texttt{compare\_\allowbreak{}models.py} & The pre-registered decision rule: seed ensembles, paired bootstrap against persistence, Holm correction, verdict table & FR-16, FR-21\\ \hline
+ \texttt{prototype/\allowbreak{}} & Python server, React web application, static dashboard and model export (Section~\ref{sec:impl_proto}) & FR-08, FR-17\\ \hline
```

### line 91
```
- The neural models are two in number, the ConvLSTM and the per-cell LSTM. A single training procedure serves both, and the same rolling-origin runner evaluates them.
+ Five neural models are implemented: the ConvLSTM and the per-cell LSTM of the first runs, and the ConvGRU, the small U-Net and the persistence-residual ConvLSTM of the pre-registered follow-up. A single training procedure serves all of them, and the same rolling-origin runner evaluates them.
```

### line 96
```
+ \subsection{Pre-Registered Models}
+ The ConvGRU replaces the ConvLSTM cell by a cell with update and reset gates and no separate cell state, and keeps the rest of the network. The U-Net reshapes the 12 input steps into the channels of one image and is a plain convolutional encoder and decoder. The recurrent networks accept any number of layers and any widths, which the tuning grid of Table~\ref{tab:locust_grid} needs. The persistence-residual ConvLSTM is a thin wrapper around the ConvLSTM, Eq.~(\ref{eq:residual}): the last input channel holds the persistence map, which is computed by the same function as the persistence baseline so that the two cannot differ, and the ConvLSTM sees only the other channels. Because its heads start at zero, the untrained network reproduces calibrated persistence exactly, which a test checks. Its code is listed in Appendix~\ref{app:code}.
```

### line 100
```
- Fitting is tied to a cut-off date, namely the forecast origin from which the model will be used. Samples may be used only if their target windows ended on or before the cut-off. For such samples alone does each of the three heads receive a label; elsewhere its mask is zero. Early stopping relies on the latest 20\% of these origins (at least three), which are held back, and training labels whose windows overlap them are removed. The loss, averaged over known cells, is the masked, positive-weighted binary cross-entropy of Eq. (\ref{eq:loss}), with the positive weight capped at 10. Settings are those of Table~\ref{tab:locust_cfg}. Of the epochs run, the weights kept are those with the best validation PR-AUC.
+ Fitting is tied to a cut-off date, namely the forecast origin from which the model will be used. Samples may be used only if their target windows ended on or before the cut-off. For such samples alone does each of the three heads receive a label; elsewhere its mask is zero. Early stopping relies on the latest 20\% of these origins (at least three), which are held back, and training labels whose windows overlap them are removed. The loss, averaged over known cells, is the masked, positive-weighted binary cross-entropy of Eq. (\ref{eq:loss}), with the positive weight capped at 10. Settings are those of Table~\ref{tab:locust_cfg}, or those of a configuration of Table~\ref{tab:locust_grid} in Wave C. Of the epochs run, the weights kept are those with the best validation PR-AUC. The same code runs on a CPU or a GPU; the device is chosen by an argument or an environment variable.
```

### line 103
```
- The target, the model, the input variant and the seed are the inputs to \texttt{run\_rolling\_nn.py}. Eight cut-offs are set, each being the first origin of a group of six evaluation origins. At each cut-off a model is fitted, warm-started from the previous one, and applied to the evaluation origins up to the next cut-off. The forecasts made so far and the model weights are saved after each refit. An interrupted run can therefore resume from the last completed refit, a provision that proved necessary in practice, since the computing environment was restarted several times during the long runs. All metrics, the bootstrap intervals and the results by half-year are computed at the end and written out with the forecast maps.
+ The target, the model, the input variant and the seed are the inputs to \texttt{run\_rolling\_nn.py}. Eight cut-offs are set, each being the first origin of a group of six evaluation origins. At each cut-off a model is fitted, warm-started from the previous one, and applied to the evaluation origins up to the next cut-off. The forecasts made so far and the model weights are saved after each refit. An interrupted run can therefore resume from the last completed refit, a provision that proved necessary in practice, since the computing environment was restarted several times during the long runs. All metrics, the bootstrap intervals and the results by half-year are computed at the end and written out with the forecast maps. Two options serve Wave C: one names a configuration of the grid, and the other replaces the 2019--2020 evaluation origins by those of the 2015--2016 development period, with results written to a separate folder so that development and test runs cannot be mixed. A resumed run reloads its settings from the configuration, not from the checkpoint; a test run of the resume path before the follow-up found and fixed a fault in which the settings were overwritten by the checkpoint.
+ \subsection{Pre-Registered Jobs and Decision}
+ \texttt{run\_jobs.py} lists the jobs of each wave of the pre-registration, skips those whose result file exists, and runs the rest in parallel, two at a time on each GPU; it stops the wave if the first four jobs all fail, so that a broken environment costs minutes rather than hours. The \texttt{kaggle} folder packages the code and the arrays as a private dataset (about 6~MB), starts the jobs in a Kaggle notebook and saves the results every ten minutes, so an interrupted session can be continued from its last output. \texttt{select\_configs.py} refuses to choose until all 192 development runs exist, applies the selection rule and writes the chosen configurations, which were committed before the test runs. \texttt{compare\_models.py} applies the decision rule: it averages the risk maps of the seeds of each model, scores each ensemble and persistence on the same 1{,}000 bootstrap resamples of forecast origins, corrects the one-sided $p$-values by the method of Holm over the family, and writes the verdict table that Chapter~\ref{ch:results} reproduces.
```

### line 109
```
- Every metric of Section~\ref{sec:locust_eval} is implemented in \texttt{metrics.py}, and known cells only enter the calculations. PR-AUC is the average precision of scikit-learn. Under the tolerant version, a known cell counts as positive when a positive lies in the same cell or an adjacent one. To obtain recall at an alert area, the top $q\%$ of known cells are flagged, pooled over all evaluation origins, and the share of positive cells among them is counted. Whole forecast origins are resampled with replacement by the block bootstrap, 500 times in the reported runs; the 2.5th and 97.5th percentiles are reported. The sets used throughout are created in one place only, \texttt{rolling.py}. It defines the evaluation origins (those whose target windows lie in 2019--2020), the groups of six origins and the training samples allowed at each cut-off.
+ Every metric of Section~\ref{sec:locust_eval} is implemented in \texttt{metrics.py}, and known cells only enter the calculations. PR-AUC is the average precision of scikit-learn. Under the tolerant version, a known cell counts as positive when a positive lies in the same cell or an adjacent one. To obtain recall at an alert area, the top $q\%$ of known cells are flagged, pooled over all evaluation origins, and the share of positive cells among them is counted. Whole forecast origins are resampled with replacement by the block bootstrap, 500 times in the reported runs; the 2.5th and 97.5th percentiles are reported. The paired bootstrap draws the same resamples for two forecasts, so that each resample compares them on the same origins, and returns the difference, its interval and the share of resamples in which the first forecast is not better, which is the one-sided $p$-value; the Holm correction multiplies the $k$-th smallest of $m$ $p$-values by $m-k+1$ and keeps the corrected values in order. The sets used throughout are created in one place only, \texttt{rolling.py}. It defines the evaluation origins (those whose target windows lie in 2019--2020), the groups of six origins and the training samples allowed at each cut-off.
```

### line 112
```
- A user of the prototype selects a forecast origin and views, side by side, the risk maps of the ConvLSTM at the three horizons, those of the persistence rule and the recorded outcome. Two modes are available. Replay mode displays the forecast made at that origin by the rolling-origin evaluation, which rests only on labels known at the time. Live mode instead loads the exported ConvLSTM weights (the sightings-and-month configuration) and runs the network on the latest 12 input steps. Origins outside the evaluation period can also be handled in this mode, although no outcome is available there for comparison. The Python standard library provides the small web server on which the application runs. Controls and maps appear on the page at the root address; \texttt{/api/forecast?origin=...} returns the forecast as JSON, and \texttt{/map?origin=...} returns the maps as an image. The same page exists in a static version, with a set of replay origins, which opens in a browser without Python (Figure~\ref{fig:proto}). This is a research demonstration of the locust module, not the integrated dashboard specified in Chapter~\ref{ch:srs}. On screen it states that the ConvLSTM did not clearly beat persistence. In Figure~\ref{fig:proto}, the top row holds the ConvLSTM risk maps at 28, 42 and 56 days and the second row the persistence maps; the row of recorded outcomes on known cells, which the dashboard shows below these maps, is not included in the figure.
+ A user of the prototype selects a forecast origin and views, side by side, the risk maps of the locust model at the three horizons, those of the persistence rule and the recorded outcome. Its model is R$^*$, the only model that passed the pre-registered rule: the last refit (cut-off 15 October 2020) of each of its five seeds is exported into one file, and the application averages the five risk maps, which is the seed ensemble that the rule scored. Two modes are available. Replay mode displays the forecasts made at that origin by the rolling-origin evaluation, which rest only on labels known at the time, averaged over the seeds; scored over all origins, these reproduce the PR-AUC of Table~\ref{tab:res_rule}. Live mode instead runs the five networks on the latest 12 input steps. Origins outside the evaluation period can also be handled in this mode, although no outcome is available there for comparison, and for origins before the cut-off the screen warns that the date was seen in training.
+ The Python standard library provides the small web server on which the application runs, and it serves a React front end with a sidebar of six tools: Forecast (the three maps for a chosen origin, a per-cell inspector and an alert planner that counts the recorded locust cells captured when only the top $q\%$ of cells are surveyed), Inputs (the 12 input steps of every channel), a What-if lab (edit the anomalies or report new sightings and run the networks again; a reported sighting also updates the persistence channel of R$^*$), Backtest (every rolling-origin forecast scored against what surveys recorded), Model comparison (every model of Chapter~\ref{ch:results} with the verdict of the decision rule) and Labels and data (the three-valued labels and survey coverage). The same forecasts exist in a static page, with a set of replay origins, which opens in a browser without Python. This is a research demonstration of the locust module, not the integrated dashboard specified in Chapter~\ref{ch:srs} and not an operational warning system. On screen it states that R$^*$ is a correction to persistence tested on one outbreak period. Figure~\ref{fig:proto} shows the Forecast tool for the origin of 6 April 2020 in replay mode: the R$^*$ forecast for the window 28 days ahead, the persistence rule and the recorded outcome, with the cells of the 10\% alert area outlined and the scores of this single forecast below the maps.
```

### line 118
```
- \includegraphics[width=\linewidth]{Figures/proto_dashboard_crop.png}
- \caption{Static dashboard of the locust prototype for a replayed forecast origin}\label{fig:proto}
+ \includegraphics[max width=\linewidth]{Figures/proto_webapp.png}
+ \caption{Forecast tool of the locust prototype in replay mode (origin 6 April 2020)}\label{fig:proto}
```

### line 126
```
- Much is shared with the locust module: the Python environment, the configuration loader, the index library and the manifest. The crop module adds scikit-learn~\cite{pedregosa2011} for the Isolation Forest~\cite{liu2008}. On GEE~\cite{gorelick2017}, Sentinel-2 Level-2A data~\cite{drusch2012} are reduced to field medians and cached as one file per chunk of fields, which allows an interrupted export to be restarted. All settings (survey season, window size, composite length, minimum coverage, peer-group levels, trees, seeds) sit in \texttt{configs/}. Next to its outputs, every run writes its configuration, seeds and manifest identifiers.
+ Much is shared with the locust module: the Python environment, the configuration loader, the index library and the manifest. The crop module adds scikit-learn~\cite{pedregosa2011} for the Isolation Forest~\cite{liu2008}. On GEE~\cite{gorelick2017}, Sentinel-2 Level-2A data~\cite{drusch2012} are reduced to field medians and cached as one file per chunk of fields, which allows an interrupted export to be restarted. All settings (survey season, window size, composite length, minimum coverage, peer-group levels, trees, seeds) sit in \texttt{configs/}. Next to its outputs, every run writes its configuration, seeds and manifest identifiers. The source files are listed in Table~\ref{tab:crop_impl_files}.
```

### line 376
```
- Test Date & Oct. 2026 & Use Case Reference(s) & UC3\\ \hline
+ Test Date & Dec. 2026 & Use Case Reference(s) & UC3\\ \hline
```

### line 380
```
- Environment & \multicolumn{3}{L{11.9cm}|}{Python 3 with PyTorch, NumPy and pytest on the training machine (two CPU cores, no GPU)}\\ \hline
+ Environment & \multicolumn{3}{L{11.9cm}|}{Python 3 with PyTorch, NumPy and pytest on a laptop-class computer (CPU only)}\\ \hline
```

### line 390
```
- Comments & \multicolumn{3}{L{11.9cm}|}{These steps need PyTorch, so they were not run again for this report; they passed when the whole suite was last run on the training machine in October 2026.}\\ \hline
+ Comments & \multicolumn{3}{L{11.9cm}|}{First run on the training machine in October 2026; run again for this report on 6 December 2026, and all passed.}\\ \hline
```

### line 406
```
- Test Date & Oct. 2026 & Use Case Reference(s) & UC4\\ \hline
+ Test Date & Dec. 2026 & Use Case Reference(s) & UC4\\ \hline
```

### line 410
```
- Environment & \multicolumn{3}{L{11.9cm}|}{Python 3 with PyTorch, NumPy and pytest on the training machine (two CPU cores, no GPU)}\\ \hline
+ Environment & \multicolumn{3}{L{11.9cm}|}{Python 3 with PyTorch, NumPy and pytest on a laptop-class computer (CPU only)}\\ \hline
```

### line 418
```
- Comments & \multicolumn{3}{L{11.9cm}|}{These steps need PyTorch, so they were not run again for this report; they passed when the whole suite was last run on the training machine in October 2026.}\\ \hline
+ Comments & \multicolumn{3}{L{11.9cm}|}{First run on the training machine in October 2026; run again for this report on 6 December 2026, and all passed.}\\ \hline
```

### line 483
```
- \FloatBarrier
+ {\setstretch{1.0}\normalsize
+ \begin{longtable}{|L{2.7cm}|L{4.6cm}|L{2.8cm}|L{3.9cm}|}
+ \caption{Test cases TC68--TC70: prototype interfaces}\label{tab:tc_prototypeinterfaces}\\
+ \endfirsthead
+ \caption[]{Test cases TC68--TC70: prototype interfaces (continued)}\\
+ \hline
+ \endhead
+ \hline
+ \multicolumn{4}{|c|}{Prototype Interfaces}\\ \hline
+ \multicolumn{4}{|c|}{Reference: \texttt{test\_prototype.py}}\\ \hline
+ Test Case ID & TC68--TC70 & QA Test Engineer & Mahhee Ibn Ahmar Bukhari\\ \hline
+ Test Case Version & 1.0 & Reviewed By & Not yet reviewed\\ \hline
+ Test Date & Dec. 2026 & Use Case Reference(s) & UC4\\ \hline
+ Revision History & \multicolumn{3}{L{11.9cm}|}{None (first version)}\\ \hline
+ Objective & \multicolumn{3}{L{11.9cm}|}{Check that the screens of the web application receive the data they need and that the exported model is the R$^*$ ensemble that passed the rule.}\\ \hline
+ Product/\allowbreak Ver/\allowbreak Module & \multicolumn{3}{L{11.9cm}|}{AgriWatch FYP-I prototype, Locust Risk Module, prototype application}\\ \hline
+ Environment & \multicolumn{3}{L{11.9cm}|}{Python 3 with PyTorch, NumPy and pytest on a laptop-class computer (CPU only)}\\ \hline
+ Assumptions & \multicolumn{3}{L{11.9cm}|}{The exported R$^*$ model and the stored rolling-origin forecasts of its five seeds are available.}\\ \hline
+ Pre-Requisite & \multicolumn{3}{L{11.9cm}|}{The prototype tests TC52--TC55 have passed.}\\ \hline
+ Step No. & Execution Description & \multicolumn{2}{L{7.3cm}|}{Procedure Result}\\ \hline
+ TC68 & Data interface of the screens & \multicolumn{2}{L{7.3cm}|}{Metadata, results, labels, coverage and the decision table are served; only R$^*$ is marked as passing; eight refits are listed}\\ \hline
+ TC69 & Inputs, backtest and what-if & \multicolumn{2}{L{7.3cm}|}{Backtest PR-AUC equals the seed ensemble of the decision table (0.604, 0.576, 0.551); no edit gives no change; a reported sighting raises the risk at its cell at every horizon}\\ \hline
+ TC70 & Exported model & \multicolumn{2}{L{7.3cm}|}{The model file holds the five seeds of R$^*$ with the tuned configuration and the cut-off of the last refit}\\ \hline
+ Comments & \multicolumn{3}{L{11.9cm}|}{Run for this report on 6 December 2026; all passed.}\\ \hline
+ \multicolumn{4}{|c|}{\tcstatus}\\ \hline
+ \end{longtable}}
+ {\setstretch{1.0}\normalsize
+ \begin{longtable}{|L{2.7cm}|L{4.6cm}|L{2.8cm}|L{3.9cm}|}
+ \caption{Test cases TC71--TC81: pre-registered follow-up}\label{tab:tc_prereg}\\
+ \endfirsthead
+ \caption[]{Test cases TC71--TC81: pre-registered follow-up (continued)}\\
+ \hline
+ \endhead
+ \hline
+ \multicolumn{4}{|c|}{Pre-Registered Follow-Up}\\ \hline
+ \multicolumn{4}{|c|}{Reference: \texttt{test\_nn\_models.py, test\_metrics\_and\_models.py, test\_sightings.py}}\\ \hline
+ Test Case ID & TC71--TC81 & QA Test Engineer & Mahhee Ibn Ahmar Bukhari\\ \hline
+ Test Case Version & 1.0 & Reviewed By & Not yet reviewed\\ \hline
+ Test Date & Dec. 2026 & Use Case Reference(s) & UC3\\ \hline
+ Revision History & \multicolumn{3}{L{11.9cm}|}{None (first version)}\\ \hline
+ Objective & \multicolumn{3}{L{11.9cm}|}{Check the models, the losses, the development period and the statistics of the pre-registered follow-up, and that no development run can reach the 2019--2020 test years.}\\ \hline
+ Product/\allowbreak Ver/\allowbreak Module & \multicolumn{3}{L{11.9cm}|}{AgriWatch FYP-I prototype, Locust Risk Module, \texttt{nn\_\allowbreak{}models.py}, \texttt{metrics.py}, \texttt{tuning.py}}\\ \hline
+ Environment & \multicolumn{3}{L{11.9cm}|}{Python 3 with PyTorch, NumPy and pytest on a laptop-class computer (CPU only)}\\ \hline
+ Assumptions & \multicolumn{3}{L{11.9cm}|}{PyTorch is installed; the configuration gives eleven input channels, or twelve for R.}\\ \hline
+ Pre-Requisite & \multicolumn{3}{L{11.9cm}|}{The neural-model tests TC46--TC51 have passed.}\\ \hline
+ Step No. & Execution Description & \multicolumn{2}{L{7.3cm}|}{Procedure Result}\\ \hline
+ TC71 & Output shape of G, U and R (three runs) & \multicolumn{2}{L{7.3cm}|}{Three maps of $28\times24$ per sample}\\ \hline
+ TC72 & R before training & \multicolumn{2}{L{7.3cm}|}{Equals the clipped persistence map at every horizon ($a_h=1$, $b_h=0$, zero correction)}\\ \hline
+ TC73 & Persistence channel & \multicolumn{2}{L{7.3cm}|}{Equals the map of the persistence baseline at every input step, for a sample of each target}\\ \hline
+ TC74 & Persistence of an edited history & \multicolumn{2}{L{7.3cm}|}{The map computed from a sightings history equals the baseline's prediction}\\ \hline
+ TC75 & Paired bootstrap and Holm correction & \multicolumn{2}{L{7.3cm}|}{Identical forecasts never win ($p=1$); a clearly better forecast has an interval above zero and $p<0.01$; Holm values equal the hand-computed ones}\\ \hline
+ TC76 & Device selection & \multicolumn{2}{L{7.3cm}|}{The device is taken from the argument, or else from the environment variable}\\ \hline
+ TC77 & Default settings & \multicolumn{2}{L{7.3cm}|}{The default configuration of the grid equals the Wave B settings}\\ \hline
+ TC78 & Grid configurations (nine runs) & \multicolumn{2}{L{7.3cm}|}{Wider and deeper networks of the three tuned models build and produce three maps}\\ \hline
+ TC79 & Focal loss & \multicolumn{2}{L{7.3cm}|}{Equals the cross-entropy when the focusing factor is zero and is smaller than it otherwise}\\ \hline
+ TC80 & Development period & \multicolumn{2}{L{7.3cm}|}{No development origin, training label or cut-off reaches the 2019--2020 test years}\\ \hline
+ TC81 & Run names & \multicolumn{2}{L{7.3cm}|}{Names of earlier runs are unchanged; development runs are kept apart from test runs}\\ \hline
+ Comments & \multicolumn{3}{L{11.9cm}|}{TC71 and TC78 are each run for several models. Run for this report on 6 December 2026; all passed.}\\ \hline
+ \multicolumn{4}{|c|}{\tcstatus}\\ \hline
+ \end{longtable}}
```

### line 546
```
- Table~\ref{tab:test_metrics} summarises the test cases of Section~\ref{sec:impl_tests}. All 67 test cases were executed and all of them passed; because three test functions are run for several inputs each, they amount to 75 test runs. No test case failed, so the test case defect density is 0\%. Defects found and fixed during development were not logged, so the test case effectiveness cannot be computed and is reported as not measured. Table~\ref{tab:traceability} traces each use case of Chapter~\ref{ch:srs} to the test-case tables that exercise it, as recorded in the Use Case Reference(s) row of each table. UC1 and UC7 are not covered by any automated test case.
+ Table~\ref{tab:test_metrics} summarises the test cases of Section~\ref{sec:impl_tests}. All 81 test cases were executed and all of them passed; because five test functions are run for several inputs each, they amount to 99 test runs. No test case failed, so the test case defect density is 0\%. Defects found and fixed during development were not logged, so the test case effectiveness cannot be computed and is reported as not measured. Table~\ref{tab:traceability} traces each use case of Chapter~\ref{ch:srs} to the test-case tables that exercise it, as recorded in the Use Case Reference(s) row of each table. UC1 and UC7 are not covered by any automated test case.
```

### line 555
```
- Number of Test Cases & 67 (75 test runs)\\ \hline
- Number of Test Cases Passed & 67\\ \hline
+ Number of Test Cases & 81 (99 test runs)\\ \hline
+ Number of Test Cases Passed & 81\\ \hline
```

### line 558
```
- Test Case Defect Density (failed $\times$ 100 / executed) & 0 $\times$ 100 / 67 = 0\%\\ \hline
+ Test Case Defect Density (failed $\times$ 100 / executed) & 0 $\times$ 100 / 81 = 0\%\\ \hline
```

### line 573
```
- UC3 & Train and evaluate the locust models & Tables~\ref{tab:tc_blocksandlabels}, \ref{tab:tc_metricsandbaselines}, \ref{tab:tc_rollingoriginprotocol}, \ref{tab:tc_recentsightings} and \ref{tab:tc_neuralmodels}\\ \hline
- UC4 & View a locust risk map & Table~\ref{tab:tc_prototype}\\ \hline
+ UC3 & Train and evaluate the locust models & Tables~\ref{tab:tc_blocksandlabels}, \ref{tab:tc_metricsandbaselines}, \ref{tab:tc_rollingoriginprotocol}, \ref{tab:tc_recentsightings}, \ref{tab:tc_neuralmodels} and \ref{tab:tc_prereg}\\ \hline
+ UC4 & View a locust risk map & Tables~\ref{tab:tc_prototype} and \ref{tab:tc_prototypeinterfaces}\\ \hline
```

### line 581
```
- \FloatBarrier
```

### line 582
```
- Small, tested Python modules that run on a laptop-class CPU make up the locust module. Its span is wide, from the SQL queries that retrieve the FAO records to a prototype that displays the forecasts. Leakage and the handling of unknown cells receive the concentration of the tests, since errors there would make the results look better than they are. What this implementation produced is reported in Chapter~\ref{ch:results}.
+ Small, tested Python modules that run on a laptop-class CPU or on free cloud GPUs make up the locust module. Its span is wide, from the SQL queries that retrieve the FAO records to the script that applies the pre-registered decision rule and a web prototype that displays the forecasts of the chosen model. Leakage and the handling of unknown cells receive the concentration of the tests, since errors there would make the results look better than they are. What this implementation produced is reported in Chapter~\ref{ch:results}.
```

## ch9.tex (22 changes)

### line 3
```
- Results from the FYP-I experiments are set out here, together with an account of what they mean. The Locust Risk Module is dealt with first. For the configurations actually run, its results address the first research question (RQ1) and cover experiments E1, E2, E4 and E5 of Table~\ref{tab:experiments}. Results for the Crop Abnormality Screening Module follow in Section~\ref{sec:res_crop}. These cover E6 to E8 in label-free form, rest entirely on evidence of tier 1 or on controlled tests, and speak to the third research question (RQ3) only partially. A script generated the locust tables from the project's result files. The crop tables, by contrast, were taken from the crop notebook's result files, although in both cases rerunning the experiments will regenerate every figure reported.
+ Results from the FYP-I experiments are set out here, together with an account of what they mean. The Locust Risk Module is dealt with first. For the configurations actually run, its results address the first research question (RQ1) and cover experiments E1, E2, E4 and E5 of Table~\ref{tab:experiments}. They include the pre-registered follow-up of Section~\ref{sec:res_prereg}, in which three further models were fixed in writing before they were run, and in which settings were then tuned on an earlier development period and tested once. Results for the Crop Abnormality Screening Module follow in Section~\ref{sec:res_crop}. These cover E6 to E8 in label-free form, rest entirely on evidence of tier 1 or on controlled tests, and speak to the third research question (RQ3) only partially. A script generated the locust tables from the project's result files. The crop tables, by contrast, were taken from the crop notebook's result files, although in both cases rerunning the experiments will regenerate every figure reported.
```

### line 6
```
- Section~\ref{sec:locust_split} describes the protocol, and the experiments adhere to it. Rolling-origin forecasts form the main evaluation. There are 45 forecast origins for each horizon, the target windows all fall in 2019--2020, scoring follows time order, and at eight cut-offs each model is refitted using only those labels whose target windows had already ended at that point. Survey-confirmed absences supply the negative examples (strategy N1). Cells whose status is unknown enter neither training nor scoring. Presence at any life stage is the primary target; presence at the breeding stage, meaning hoppers or bands, is the secondary one. Comparison rests on PR-AUC over known cells. Prevalence, the value obtained by ranking at random, provides the reference point against which each score is read, and 95\% intervals are obtained from a block bootstrap over forecast origins based on 500 resamples. Table~\ref{tab:ladder} lists the models. For the neural models, two input variants were used, as set out in Section~\ref{sec:locust_variants}. A single run with seed 0 is the norm unless a different arrangement is stated. Three seeds were run for the main ConvLSTM configuration, namely the any-stage target with sightings and month as inputs. Nothing was tuned against the rolling-origin results.
+ Section~\ref{sec:locust_split} describes the protocol, and the experiments adhere to it. Rolling-origin forecasts form the main evaluation. There are 45 forecast origins for each horizon, the target windows all fall in 2019--2020, scoring follows time order, and at eight cut-offs each model is refitted using only those labels whose target windows had already ended at that point. Survey-confirmed absences supply the negative examples (strategy N1). Cells whose status is unknown enter neither training nor scoring. Presence at any life stage is the primary target; presence at the breeding stage, meaning hoppers or bands, is the secondary one. Comparison rests on PR-AUC over known cells. Prevalence, the value obtained by ranking at random, provides the reference point against which each score is read, and 95\% intervals are obtained from a block bootstrap over forecast origins based on 500 resamples. Table~\ref{tab:ladder} lists the models. For the neural models, two input variants were used, as set out in Section~\ref{sec:locust_variants}. The 95\% intervals belong to single runs; a model run with several seeds is summarised by the mean and standard deviation over its seeds.
+ The runs were made in two stages. In the first, every baseline and the environment-only neural models were run once, with seed 0, and the ConvLSTM with sightings and month input was run with three seeds; these runs used two CPU cores and the settings of Table~\ref{tab:locust_cfg}. In the second, which followed the mid-term evaluation, the pre-registration of Section~\ref{sec:locust_prereg} was written and committed before any new model was trained. It completed the seeds of the first design (three seeds of the per-cell LSTM and of the ConvLSTM with sightings and month for both targets), added the ConvGRU, the small U-Net and the persistence-residual ConvLSTM with three seeds each (Wave B), and then tuned the settings of three models on 2015--2016 and ran the chosen settings once on 2019--2020 with five seeds (Wave C). These runs used two NVIDIA T4 GPUs; GPU arithmetic is not bit-identical to CPU arithmetic, so a seed run on the two kinds of hardware can give slightly different numbers. No setting of any model was chosen on the 2019--2020 results.
```

### line 11
```
- For the primary target, results are reported in several forms: for all models, across seeds, through operational metrics, broken down by period, and as a single illustrative forecast.
+ For the primary target, results are reported in several forms: for all models, across seeds, through operational metrics, broken down by period, and as a single illustrative forecast. Whether any model beats the persistence rule is decided in Section~\ref{sec:res_prereg}.
```

### line 14
```
- Rolling-origin PR-AUC for the primary target, for every model, appears in Table~\ref{tab:res_any} and Figure~\ref{fig:res_bars}. At each of the three horizons, prevalence stands at about 0.37. In the table, a dagger marks an interval that lies wholly above prevalence, and every run is single seed except where stated. In the figure, whiskers show the 95\% block-bootstrap interval, except for the ConvLSTM with sightings and month input, where they show one standard deviation over three seeds; the dashed line is the prevalence, the score of a random ranking.
+ Rolling-origin PR-AUC for the primary target, for every model, appears in Table~\ref{tab:res_any} and Figure~\ref{fig:res_bars}. At each of the three horizons, prevalence stands at about 0.37. In the table, a dagger marks an interval that lies wholly above prevalence, and a model run with several seeds is given as its mean and standard deviation over the seeds. In the figure, whiskers show the 95\% block-bootstrap interval of single runs, or one standard deviation over seeds for B3 and M with sightings and month, R and R$^*$; the dashed line is the prevalence, the score of a random ranking.
```

### line 24
```
- The table supports four points. At every horizon, the classical models fed only environmental anomalies (B0 to B2b) fall below random ranking, their PR-AUC lying between 0.27 and 0.32. Neural models given the same environmental inputs fare better than those classical models, yet remain near random ranking: scores run from 0.35 to 0.39 for the ConvLSTM and from 0.40 to 0.41 for the per-cell LSTM, and for both models the intervals contain the prevalence. Ahead of all single models at 28 and 42 days sits a rule that uses recent sightings and nothing else. This persistence rule reaches a PR-AUC of 0.53 at 28 days, and its interval lies wholly above prevalence. Learned models do not overtake it once sightings are added to them. With sightings included, the tree ensembles obtain 0.31 to 0.42, the per-cell LSTM 0.39 to 0.43, and the ConvLSTM with sightings and month averages 0.43 to 0.45.
+ The table supports five points. At every horizon, the classical models fed only environmental anomalies (B0 to B2b) fall below random ranking, their PR-AUC lying between 0.27 and 0.32. Neural models given the same environmental inputs fare better than those classical models, yet remain near random ranking: scores run from 0.35 to 0.39 for the ConvLSTM and from 0.40 to 0.41 for the per-cell LSTM, and for both models the intervals contain the prevalence. Ahead of all the models of the first runs at 28 and 42 days sits a rule that uses recent sightings and nothing else. This persistence rule reaches a PR-AUC of 0.53 at 28 days, and its interval lies wholly above prevalence. Learned models that must find the value of the sightings by themselves do not overtake it once sightings are added to them. With sightings included, the tree ensembles obtain 0.31 to 0.42, and the per-cell LSTM, the ConvLSTM, the ConvGRU and the U-Net with sightings and month average 0.40 to 0.46 over their seeds, with or without tuned settings. Only the two models that start from the persistence map and learn a correction to it score above persistence on average: R reaches 0.53, 0.49 and 0.46 with its default settings, and R$^*$, with the settings chosen on 2015--2016, 0.55, 0.52 and 0.50.
```

### line 27
```
- The three seeds run for the main ConvLSTM configuration are shown in Table~\ref{tab:res_seeds}. They differ considerably. PR-AUC at 28 days spans 0.389 to 0.495. That spread of about 0.1 is roughly the size of the gap separating the mean from the persistence rule. Even the strongest seed, at 0.495, stays below persistence at 28 days (0.526), although it moves above it at 42 and 56 days; the weakest seed sits near prevalence at every horizon. A lone seed, in other words, might have made the ConvLSTM appear either competitive with persistence or wholly without skill. Averaging over three seeds gives the more defensible picture, and on that average the model trails persistence at 28 and 42 days and matches it at 56 days.
+ The three seeds run for the main ConvLSTM configuration are shown in Table~\ref{tab:res_seeds}. They differ considerably. PR-AUC at 28 days spans 0.389 to 0.495. That spread of about 0.1 is roughly the size of the gap separating the mean from the persistence rule. Even the strongest seed, at 0.495, stays below persistence at 28 days (0.526), although it moves above it at 42 and 56 days; the weakest seed sits near prevalence at every horizon. A lone seed, in other words, might have made the ConvLSTM appear either competitive with persistence or wholly without skill. Averaging over three seeds gives the more defensible picture, and on that average the model trails persistence at 28 and 42 days and matches it at 56 days. The same spread is the reason why the pre-registered rule of Section~\ref{sec:res_prereg} judges every model by the mean over its seeds and by the forecast obtained by averaging the risk maps of all its seeds (the seed ensemble), never by its best seed.
```

### line 31
```
- \subsection{Alert-Area and Spatially Tolerant Metrics}
- For the 28-day horizon, Table~\ref{tab:res_ops} sets out three further quantities: how many of the positive cells are captured when the flagged set is restricted to the 10\% of known cells assigned the highest predicted risk, the spatially tolerant forms of the metrics, and the Brier score. In a 10\% alert area, random ranking would capture 10\% of positives. The classical environment-only models capture only 3\% to 7\%, which is worse than random. Persistence captures 17\%, rising to 35\% if a positive counts when it lies in a cell next to a flagged one, and it again ranks first. Depending on seed, the ConvLSTM with sightings and month captures between 10\% and 15\%. Scores for all models rise under the tolerant metrics, indicating that many errors are near misses, but the ordering of the models is unchanged.
+ \subsection{Alert-Area and Spatially Tolerant Metrics}\label{sec:res_any_ops}
+ For the 28-day horizon, Table~\ref{tab:res_ops} sets out three further quantities: how many of the positive cells are captured when the flagged set is restricted to the 10\% of known cells assigned the highest predicted risk, the spatially tolerant forms of the metrics, and the Brier score. In a 10\% alert area, random ranking would capture 10\% of positives. The classical environment-only models capture only 3\% to 7\%, which is worse than random. Persistence captures 17\%, rising to 35\% if a positive counts when it lies in a cell next to a flagged one, and among the models of the first runs it again ranks first. Averaged over their seeds, the neural models with sightings and month capture 9\% to 16\%. R and R$^*$ capture 17\% and 18\% per seed, level with persistence; the seed ensemble of R$^*$ captures 21\% at 28 and 42 days and 20\% at 56 days, against 17\%, 16\% and 14\% for persistence, and its Brier score is 0.233 to 0.249 against 0.266 to 0.307. Scores for all models rise under the tolerant metrics, indicating that many errors are near misses, but the ordering of the models is unchanged.
```

### line 37
```
- Pooled scores conceal substantial variation from one period to another (Table~\ref{tab:res_period}). During the second half of 2019, when the upsurge was at its peak, positives made up 87\% of known cells. Every model in the table then scores between 0.80 and 0.93, a range that reveals little. The second half of 2020 presents the opposite picture: positives account for just 3\% of known cells, and no score exceeds 0.12. In the first half of 2019 the highest score belongs to the LightGBM model with sightings (0.75), whereas the environment-only neural models fall well short of prevalence, recording 0.22 and 0.30 against 0.33. Logistic regression leads in the first half of 2020, with 0.50. Leadership changes from period to period; no model holds it throughout.
+ Pooled scores conceal substantial variation from one period to another (Table~\ref{tab:res_period}). During the second half of 2019, when the upsurge was at its peak, positives made up 87\% of known cells. Every model in the table then scores between 0.80 and 0.93, a range that reveals little. The second half of 2020 presents the opposite picture: positives account for just 3\% of known cells, and no score exceeds 0.12. In the first half of 2019 the highest score belongs to the LightGBM model with sightings (0.75), followed by R$^*$ (0.74) and R (0.73), all well above persistence (0.53), whereas the environment-only neural models fall well short of prevalence, recording 0.22 and 0.30 against 0.33. Logistic regression leads in the first half of 2020, with 0.50, and there R$^*$ (0.40) is slightly below persistence (0.44). Leadership changes from period to period; no model holds it throughout, and the advantage of R$^*$ over persistence in the pooled score comes mainly from the first half of 2019, when the upsurge was building.
```

### line 44
```
+ Forecasts for the 28-day horizon issued at the origin of 6 April 2020 are displayed in Figure~\ref{fig:res_maps}, alongside the outcome that was recorded. The target window begins on 4 May 2020. Among the 672 cells, a label is known for 267 in that window, and 143 of those are positive. High risk is spread by the environment-only ConvLSTM across much of the region. Both the ConvLSTM with sightings and month and the persistence rule instead place risk in a small number of areas near recent records. R$^*$ keeps the persistence pattern but spreads moderate risk over a broader band in the centre of the region, where many of the positive cells of the outcome lie; several positive cells in the north and east are still marked as low risk by every forecast. In reading order, the panels show the environment-only ConvLSTM, the ConvLSTM with sightings and month (seed 1), the persistence rule, the five-seed R$^*$ ensemble and the recorded outcome (red: positive, blue: confirmed absence, grey: unknown); each map has its own colour scale, and the axes give longitude and latitude in degrees.
```

### line 48
```
- \includegraphics[scale=1.40]{Figures/ch9_maps_p1.pdf}\hspace{0.03\textwidth}%
- \includegraphics[scale=1.40]{Figures/ch9_maps_p2.pdf}\\[2mm]
- \includegraphics[scale=1.40]{Figures/ch9_maps_p3.pdf}\hspace{0.03\textwidth}%
- \includegraphics[scale=1.40]{Figures/ch9_maps_p4.pdf}
+ \includegraphics[scale=1.0]{Figures/ch9_maps_p1.pdf}\hspace{0.02\textwidth}%
+ \includegraphics[scale=1.0]{Figures/ch9_maps_p2.pdf}\hspace{0.02\textwidth}%
+ \includegraphics[scale=1.0]{Figures/ch9_maps_p3.pdf}\\[2mm]
+ \includegraphics[scale=1.0]{Figures/ch9_maps_p4.pdf}\hspace{0.02\textwidth}%
+ \includegraphics[scale=1.0]{Figures/ch9_maps_p5.pdf}
```

### line 56
```
- Forecasts for the 28-day horizon issued at the origin of 6 April 2020 are displayed in Figure~\ref{fig:res_maps}, alongside the outcome that was recorded. The target window begins on 4 May 2020. Among the 672 cells, a label is known for 267 in that window, and 143 of those are positive. High risk is spread by the environment-only ConvLSTM across much of the region. Both the ConvLSTM with sightings and month and the persistence rule instead place risk in a small number of areas near recent records. In the observed outcome, many positive cells lie where none of these forecasts indicates high risk. From left to right, the panels show the environment-only ConvLSTM, the ConvLSTM with sightings and month (seed 1), the persistence rule and the recorded outcome (red: positive, blue: confirmed absence, grey: unknown); the axes give longitude and latitude in degrees.
+ \section{Locust Module: Pre-Registered Follow-Up}\label{sec:res_prereg}
+ After the mid-term evaluation no neural model had beaten the persistence rule. Rather than trying models until one did, the follow-up was fixed in writing before it was run (Section~\ref{sec:locust_prereg}): which models, which settings, which seeds, and the rule that decides whether a model beats persistence. This section reports the follow-up in the order in which it was run.
```

### line 59
```
+ \subsection{Default Settings (Wave B)}
+ The ConvGRU (G), the small U-Net (U) and the persistence-residual ConvLSTM (R) were run with the settings of the ConvLSTM, three seeds each. G and U score like the ConvLSTM, 0.41 to 0.45 on average, below persistence at 28 days. R is above persistence at every horizon on average over its seeds, and its seed ensemble is 0.045, 0.069 and 0.077 above persistence at 28, 42 and 56 days (Table~\ref{tab:res_rule}). With the twelve comparisons planned for this wave the Holm-corrected $p$-values of R were 0.71, 0.088 and 0.084, above the threshold of 0.05, so under the rule no model of Wave B beats persistence, and R was reported as promising rather than as better. In the final family of 21 comparisons used below, the corrected values of R are 1.000, 0.136 and 0.126.
+ \subsection{Tuning on a Development Period (Wave C)}
+ Wave C asked whether better settings would help, without using the 2019--2020 test to choose them. R, M and G were each run with 32 configurations, the combinations of two widths, two depths, two training lengths, two learning rates and two loss functions (Table~\ref{tab:locust_grid}), with two seeds each, on a development period whose target windows lie in 2015--2016 and with training labels from 2008 that had ended by each cut-off. For each model the configuration with the best development score was chosen and committed before any tuned model was run on 2019--2020. Table~\ref{tab:res_wavec} gives the result of the selection, as PR-AUC averaged over the three horizons and two seeds (the development prevalence is 0.229); the default setting \texttt{s2-short-hi-bce} is the one used in Wave B.
+ \input{results/res_wavec.tex}
+ The default setting of Waves A and B ranked 25th, 28th and 15th of 32 on the development period, and for all three models the chosen setting is the wider network (64 and 128 channels) with the lower learning rate. The gains are partly selection noise: each factor on its own moved the development score by only 0.01 to 0.03, about the same as the standard deviation between two seeds of one configuration, so the best of 32 configurations is likely to look better on the development period than it will on new data.
+ \subsection{Final Test of the Tuned Models}
+ The three chosen configurations, R$^*$, M$^*$ and G$^*$, were run once on 2019--2020 with five seeds each and scored with the pre-registered rule, which now covers seven models at three horizons. Table~\ref{tab:res_rule} gives every comparison of the rule of Section~\ref{sec:locust_prereg}, and Figure~\ref{fig:res_rule} shows the difference between each seed ensemble and persistence with its 95\% paired block-bootstrap interval, not corrected for multiple comparisons; a filled marker means that the model beats persistence at that horizon under the rule.
+ \input{results/res_rule.tex}
+ \begin{figure}[htbp]
+ \centering
+ \includegraphics[max width=\linewidth]{Figures/ch9_rule.pdf}
+ \caption{Difference in PR-AUC between each seed ensemble and persistence, any-stage target}\label{fig:res_rule}
+ \end{figure}
+ R$^*$ beats persistence at all three horizons under the rule. Its seed mean is above persistence at each horizon (0.545, 0.515 and 0.499 against 0.526, 0.470 and 0.430), its seed ensemble scores 0.604, 0.576 and 0.551, and in none of the 1{,}000 bootstrap resamples did the ensemble score at or below persistence, so the one-sided $p$-value is below 0.001 at every horizon and remains below 0.05 after the Holm correction over 21 comparisons. It therefore beats persistence overall, which the rule defines as at least two of three horizons. It is the only model that does. M$^*$ and G$^*$ did not keep their gains on the development period: their seed means are below persistence at 28 and 42 days, and none of their corrected $p$-values is below 0.885.
+ Table~\ref{tab:res_rstar} shows the five seeds of R$^*$. They are less spread than those of the ConvLSTM, but one seed (0.485 at 28 days) is still below persistence, and the interval of every single seed overlaps the interval of persistence. The decision therefore rests on the paired comparison of the seed ensemble on the same forecast origins, not on single runs. Two further checks were made after the decision and are reported as description only. First, an ensemble of five seeds could win simply because it averages more maps than the three-seed ensembles of Wave B; every one of the ten possible ensembles of three of the five seeds of R$^*$ also scores above persistence at all three horizons (0.545 to 0.620 at 28 days, 0.525 to 0.587 at 42 days and 0.514 to 0.558 at 56 days). Second, the ensemble is also better calibrated than persistence and captures more positives in a 10\% alert area (Section~\ref{sec:res_any_ops}).
+ \input{results/res_rstar.tex}
```

### line 87
```
- Prevalence for the secondary target, a record of hoppers or bands, is about 0.17 (Table~\ref{tab:res_breeding}). Once again the classical environment-only models score below random ranking, at 0.11 to 0.15, while the tree ensembles with sightings cluster at or below that level. Persistence obtains 0.37, 0.29 and 0.24 at 28, 42 and 56 days respectively. Only at 28 days, however, does its interval lie entirely above prevalence. In Table~\ref{tab:res_breeding}, a dagger marks an interval that lies wholly above prevalence, and all runs are single seed.
+ Prevalence for the secondary target, a record of hoppers or bands, is about 0.17 (Table~\ref{tab:res_breeding}). This target is reported descriptively only: no decision rule is applied to it and no setting was tuned for it. Once again the classical environment-only models score below random ranking, at 0.11 to 0.15, while the tree ensembles with sightings cluster at or below that level. Persistence obtains 0.37, 0.29 and 0.24 at 28, 42 and 56 days respectively. Only at 28 days, however, does its interval lie entirely above prevalence. In Table~\ref{tab:res_breeding}, a dagger marks an interval that lies wholly above prevalence, and a model run with several seeds is given as its mean and standard deviation over the seeds.
```

### line 91
```
- Here the environment-only neural models behave differently from the any-stage case: their point estimates exceed prevalence. At all horizons the ConvLSTM scores between 0.24 and 0.26, with intervals whose lower ends approach prevalence. The per-cell LSTM records 0.20 at 28 days and 0.34 and 0.35 at 42 and 56 days. At those two longer horizons its intervals lie wholly above prevalence, and its point estimates exceed those of persistence, which are 0.29 and 0.24. Caution is required. These runs used one seed, the intervals for the per-cell LSTM and for persistence overlap, and the any-stage experiments demonstrated how far one seed can shift a score. What is reported here is therefore a lead for FYP-II to examine with additional seeds, not a settled finding. Even so, no other experiment produced a case in which a model restricted to environmental inputs outperformed persistence, and the pattern accords with the underlying ecology. Hoppers and bands arise where eggs were laid following rain, and that is precisely the signal carried by the soil-moisture and rainfall channels. Adults and swarms, by contrast, may arrive from somewhere else.
+ Here the environment-only neural models behave differently from the any-stage case: their point estimates exceed prevalence. At all horizons the ConvLSTM scores between 0.24 and 0.26, with intervals whose lower ends approach prevalence. The per-cell LSTM records 0.20 at 28 days and 0.34 and 0.35 at 42 and 56 days. At those two longer horizons its intervals lie wholly above prevalence, and its point estimates exceed those of persistence, which are 0.29 and 0.24. Caution is required. These runs used one seed, the intervals for the per-cell LSTM and for persistence overlap, and the any-stage experiments demonstrated how far one seed can shift a score. What is reported here is therefore a lead for FYP-II to examine with additional seeds, not a settled finding. Even so, no other experiment produced a case in which a model restricted to environmental inputs outperformed persistence, and the pattern accords with the underlying ecology. Hoppers and bands arise where eggs were laid following rain, and that is precisely the signal carried by the soil-moisture and rainfall channels. Adults and swarms, by contrast, may arrive from somewhere else. Among the models with sightings and month, which were all run with three seeds, R is again the strongest (0.43, 0.36 and 0.32), above persistence at every horizon, and G is above persistence at 42 and 56 days; the per-cell LSTM and the U-Net are at or below persistence.
```

### line 98
```
- \section{Assessment Against the Success Criterion}
- Section~\ref{sec:locust_eval} records the success criterion, which was settled before any ConvLSTM result was available: an advantage for the ConvLSTM would be shown only if, for at least two of the three horizons, its rolling-origin PR-AUC surpassed both the persistence rule and the better of B2 and B3 by a margin exceeding the bootstrap interval. No configuration satisfies that test. At every horizon, the environment-only ConvLSTM falls below persistence and below the per-cell LSTM alike. Averaged over three seeds, the ConvLSTM with sightings and month falls below persistence at 28 and 42 days and draws level at 56 days; at every horizon its intervals overlap those of persistence and those of the per-cell LSTM. For the configurations run, RQ1 must therefore be answered in the negative: on the 2019--2020 invasion, the ConvLSTM demonstrated no advantage over the baselines.
+ \section{Assessment Against the Success Criteria}\label{sec:res_assess}
+ Two criteria were fixed in advance, and both are applied here as written. Section~\ref{sec:locust_eval} records the first, the success criterion, which was settled before any ConvLSTM result was available: an advantage for the ConvLSTM would be shown only if, for at least two of the three horizons, its rolling-origin PR-AUC surpassed both the persistence rule and the better of B2 and B3 by a margin exceeding the bootstrap interval. No ConvLSTM configuration satisfies that test, with default or tuned settings. At every horizon, the environment-only ConvLSTM falls below persistence and below the per-cell LSTM alike. Averaged over three seeds, the ConvLSTM with sightings and month falls below persistence at 28 and 42 days and draws level at 56 days; at every horizon its intervals overlap those of persistence and those of the per-cell LSTM. 
+ The second is the decision rule of the pre-registration (Section~\ref{sec:locust_prereg}), which applies to every model of the follow-up. R$^*$ meets it at all three horizons, and no other model meets it at any horizon. The two criteria differ in one respect that matters for R$^*$: the first compares the intervals of separate models, whereas the rule compares two forecasts of the same origins with a paired bootstrap, which is the appropriate test when both models forecast the same events. Read as a comparison of separate intervals, the first criterion would not be met by R$^*$ either, because the intervals of its single seeds overlap that of persistence. The answer to RQ1 is therefore that a plain ConvLSTM did not demonstrate an advantage over the persistence rule on the 2019--2020 invasion, and that a ConvLSTM that learns a correction to the persistence map did, under the pre-registered rule.
```

### line 104
```
- Three matters are taken up below: the reasons why persistence is not beaten by the neural models, the place of these findings alongside published work, and what the findings do establish.
+ Three matters are taken up below: the reasons why persistence is not beaten by most neural models and why R$^*$ beats it, the place of these findings alongside published work, and what the findings do establish.
```

### line 106
```
- \subsection{Why the Neural Models Do Not Beat Persistence}
- The data themselves offer several explanations. To begin with, environmental anomalies provide little that can be used for the any-stage target in this region. Within the training block, the rainfall anomaly at the final input step has a ROC-AUC of 0.62 for the 28-day label, while the corresponding figure for the NDVI anomaly is 0.50, equivalent to chance. Positives are also scarce in the training years. Between 2008 and 2018 the box contains 1,291 positive cell-steps across all life stages, and only 63 for hoppers or bands. Nor does the 2019--2020 upsurge resemble the preceding years, leaving a model fitted on those years with little relevant material from which to learn. The upsurge itself lasted for months. Recent records of locusts are consequently a reliable indication of where later records will occur, and persistence exploits exactly that indication without needing to learn it. Finally, origins close together in time are strongly correlated and the records themselves are heavily clustered. Independent events are therefore few in effective terms, and intervals around every comparison are wide. The validation block illustrates how unstable even the value of recent sightings can be: there, cells with a record during the previous three steps were positive in 42\% of cases, against 47\% for other known cells, so recent sightings conferred no advantage in that period.
+ \subsection{Why Most Neural Models Do Not Beat Persistence}
+ The data themselves offer several explanations of why the plain networks fall short. To begin with, environmental anomalies provide little that can be used for the any-stage target in this region. Within the training block, the rainfall anomaly at the final input step has a ROC-AUC of 0.62 for the 28-day label, while the corresponding figure for the NDVI anomaly is 0.50, equivalent to chance. Positives are also scarce in the training years. Between 2008 and 2018 the box contains 1,291 positive cell-steps across all life stages, and only 63 for hoppers or bands. Nor does the 2019--2020 upsurge resemble the preceding years, leaving a model fitted on those years with little relevant material from which to learn. The upsurge itself lasted for months. Recent records of locusts are consequently a reliable indication of where later records will occur, and persistence exploits exactly that indication without needing to learn it. A network given the sightings must learn that rule from a few hundred correlated origins. Finally, origins close together in time are strongly correlated and the records themselves are heavily clustered. Independent events are therefore few in effective terms, and intervals around every comparison are wide. The validation block illustrates how unstable even the value of recent sightings can be: there, cells with a record during the previous three steps were positive in 42\% of cases, against 47\% for other known cells, so recent sightings conferred no advantage in that period.
+ \subsection{Why the Persistence-Residual Model Does}
+ R$^*$ is given the persistence map as an input and starts from it: at initialisation its forecast is exactly a calibrated version of persistence, and training can only add a correction. It therefore does not have to rediscover the strongest signal in the data, and its training data are spent on what persistence misses, such as the spread of risk to cells next to recent records (Figure~\ref{fig:res_maps}). Two observations limit what this shows. Its advantage comes mainly from the first half of 2019, when the upsurge was building, and in 2020 it is slightly below persistence (Table~\ref{tab:res_period}). And R was included in Wave C because it was the best model of Wave B on the same 2019--2020 period, so the final test of R$^*$ is not fully independent of that period; this was stated in the pre-registration before Wave C was run. The tuned settings were chosen on 2015--2016 only, and the fact that tuning did not help M or G shows that a good development score alone does not guarantee a gain.
```

### line 113
```
- Published studies reviewed in Chapter~\ref{ch:lr} point in the same direction. In PLAN~\cite{tabar2021}, report history supplied most of the skill. Removing it reduced the F1 score from 0.79 to 0.62, and the horizon considered was only one to four days. AgriWatch works at four to eight weeks, and there too persistence is the strongest model. EarthNet2021~\cite{requena2021} reported that deep models could outperform a persistence baseline on its main test sets, but not on its full seasonal-cycle test. The HKO-7 benchmark~\cite{shi2017} likewise showed that a convolutional recurrent network does not beat a non-learned method as a matter of course. High scores reported elsewhere for locust presence require care in interpretation. G\'omez et al.~\cite{gomez2019} and the base paper~\cite{yusuf2024} quantify different things, on different data: presence separated from comparison locations at the moment of observation in one case, and breeding-ground prediction in Africa, using their own labels, in the other. Neither figure can be placed directly beside a forecast made four to eight weeks in advance and assessed against absences confirmed by survey.
+ Published studies reviewed in Chapter~\ref{ch:lr} point in the same direction. In PLAN~\cite{tabar2021}, report history supplied most of the skill. Removing it reduced the F1 score from 0.79 to 0.62, and the horizon considered was only one to four days. AgriWatch works at four to eight weeks, and there too the history of reports, in the form of the persistence rule, is the strongest single source of skill. EarthNet2021~\cite{requena2021} reported that deep models could outperform a persistence baseline on its main test sets, but not on its full seasonal-cycle test. The HKO-7 benchmark~\cite{shi2017} likewise showed that a convolutional recurrent network does not beat a non-learned method as a matter of course. Here, too, a convolutional recurrent network beats persistence only when it is built on top of it. High scores reported elsewhere for locust presence require care in interpretation. G\'omez et al.~\cite{gomez2019} and the base paper~\cite{yusuf2024} quantify different things, on different data: presence separated from comparison locations at the moment of observation in one case, and breeding-ground prediction in Africa, using their own labels, in the other. Neither figure can be placed directly beside a forecast made four to eight weeks in advance and assessed against absences confirmed by survey.
```

### line 116
```
- It would be wrong to read these results as showing that a ConvLSTM has no use in locust forecasting. The narrower conclusion is that, over three seeds and under the settings adopted, it failed to outperform an elementary rule during one upsurge in one region. The worth of the evaluation design is what the results do establish. Had persistence been omitted, the ConvLSTM with sightings would have presented as a success, because its PR-AUC exceeds prevalence at every horizon. Had only one seed been run, the best of them might have been the figure reported. Had rolling-origin forecasts and masked labels not been used, leakage, or the treatment of unknown cells as negatives, could have yielded far higher figures. The principal contributions of the locust module to date are therefore the open dataset, labels that admit three values, and a protocol that controls leakage, together with the breeding-stage lead that FYP-II will put to the test.
+ The results show that, on one upsurge in one region, the plain ConvLSTM and the other networks tested did not beat an elementary rule based on recent sightings, and that a ConvLSTM that learns a correction to that rule did, by 0.08 to 0.12 in PR-AUC, under a decision rule fixed before it was run. They do not show that R$^*$ would beat persistence in a quieter period, for the breeding stage or in operation. The results also establish the worth of the evaluation design. Had persistence been omitted, the ConvLSTM with sightings would have presented as a success, because its PR-AUC exceeds prevalence at every horizon. Had only one seed been run, the best of them might have been the figure reported. Had no rule been written down in advance, tuning could have continued until a model happened to win. Had rolling-origin forecasts and masked labels not been used, leakage, or the treatment of unknown cells as negatives, could have yielded far higher figures. The principal contributions of the locust module to date are therefore the open dataset, labels that admit three values, and a protocol that controls leakage, together with a pre-registered model that improves on the persistence rule over the 2019--2020 invasion and the breeding-stage lead that FYP-II will put to the test.
```

### line 119
```
- Several restrictions attach to these findings. They derive from a single upsurge in a single region, from records that are clustered and that also reflect the movements of surveyors. Negatives have been drawn solely from survey-confirmed absences (N1), so the influence of the strategy for selecting negative examples (RQ2) remains unknown. One seed underlies most neural runs. The main ConvLSTM configuration has three seeds, short of the five planned at the outset. To fit within the CPU time available, training settings had to be scaled back from the initial plan. No untouched test set survives, because the rolling-origin period overlaps both the validation and the test blocks, and the climatology incorporates input data from 2019. Models that use sightings rest on an assumption that may fail in operation, namely that records are present in the database when the forecast origin is reached. Part of India, as well as part of Pakistan, lies inside the study box. Neither the event lead time nor the calibration curves described in Section~\ref{sec:locust_eval} has yet been calculated.
+ Several restrictions attach to these findings. They derive from a single upsurge in a single region, from records that are clustered and that also reflect the movements of surveyors. Negatives have been drawn solely from survey-confirmed absences (N1), so the influence of the strategy for selecting negative examples (RQ2) remains unknown. The neural models of the follow-up have three or five seeds, but the environment-only neural runs, including the per-cell LSTM that leads on the breeding-stage target, still have one. To fit within the CPU time available, the settings of the first runs had to be scaled back from the initial plan, and the later runs used GPUs, which do not reproduce CPU runs exactly. R$^*$ was tuned on 2015--2016, but R was selected for tuning because of its 2019--2020 result, so its final test is not fully independent of that period, and its advantage is concentrated in the first half of 2019. No untouched test set survives, because the rolling-origin period overlaps both the validation and the test blocks, and the climatology incorporates input data from 2019. Models that use sightings, R and R$^*$ included, rest on an assumption that may fail in operation, namely that records are present in the database when the forecast origin is reached. Part of India, as well as part of Pakistan, lies inside the study box. Neither the event lead time nor the calibration curves described in Section~\ref{sec:locust_eval} has yet been calculated.
```

### line 210
```
- Variants of the main run are compared in Table~\ref{tab:crop_abl}. Increasing the number of trees steadies the score across seeds, with stability rising from 0.961 at 200 trees to 0.982 at 500 and 0.991 at 1,000, yet the ranking itself barely moves: Spearman correlation with the main run is 0.998 and 0.999 respectively. The choice of 500 trees is therefore retained. Fitting a separate forest for each peer group alters the ranking more substantially, giving a Spearman correlation of 0.932 and an overlap of 82\% in the top 10\%, and it costs roughly 25 times as much fitting time, at 79 s against 3 s per seed. Restricting the inputs to the 11 NDVI features produces the largest change of all, with a Spearman correlation of 0.642 and an overlap of 57\%. Multiband features evidently carry information absent from NDVI alone. Whether that information bears on health cannot be known in the absence of labels.
+ Variants of the main run are compared in Table~\ref{tab:crop_abl} and Figure~\ref{fig:crop_abl}. Increasing the number of trees steadies the score across seeds, with stability rising from 0.961 at 200 trees to 0.982 at 500 and 0.991 at 1,000, yet the ranking itself barely moves: Spearman correlation with the main run is 0.998 and 0.999 respectively. The choice of 500 trees is therefore retained. Fitting a separate forest for each peer group alters the ranking more substantially, giving a Spearman correlation of 0.932 and an overlap of 82\% in the top 10\%, and it costs roughly 25 times as much fitting time, at 79 s against 3 s per seed. Restricting the inputs to the 11 NDVI features produces the largest change of all, with a Spearman correlation of 0.642 and an overlap of 57\%. Multiband features evidently carry information absent from NDVI alone. Whether that information bears on health cannot be known in the absence of labels.
```

### line 295
```
- For the 2019--2020 invasion, the picture is plain. Models supplied only with anomalies in vegetation and weather do not forecast locust presence at any life stage clearly better than random ranking. A rule resting on recent sightings does. Neither the per-cell LSTM nor the ConvLSTM outperforms that rule, and the success criterion settled in advance goes unmet. The breeding-stage target behaves differently: there the environment-only neural models score above chance, and at 42 and 56 days, in a run based on a single seed, the per-cell LSTM scores above persistence. Conclusions for FYP-I are drawn in Chapter~\ref{ch:conclusion}, which also specifies the experiments to be added in FYP-II. Turning to the crop module, the ranking obtained for 19,919 wheat fields is stable and forms as the season progresses. Peer normalisation identifies injected anomalies far better than a rule based on NDVI alone, yet the Isolation Forest fails to outperform the simpler peer-median deviation. Until labels that have been verified become available, no claim is made about accuracy on fields that are truly stressed.
+ For the 2019--2020 invasion, the picture is plain. Models supplied only with anomalies in vegetation and weather do not forecast locust presence at any life stage clearly better than random ranking. A rule resting on recent sightings does. Neither the per-cell LSTM, the ConvLSTM, the ConvGRU nor the U-Net outperforms that rule, with default or tuned settings, and the success criterion settled in advance for the ConvLSTM goes unmet. A ConvLSTM that learns a correction to the persistence map, with settings tuned on 2015--2016 (R$^*$), does beat persistence at all three horizons under the pre-registered rule, mainly through its forecasts in the first half of 2019. The breeding-stage target, reported descriptively, behaves differently: there the environment-only neural models score above chance, and at 42 and 56 days, in a run based on a single seed, the per-cell LSTM scores above persistence; among the models with sightings and month, the persistence-residual ConvLSTM leads. Conclusions for FYP-I are drawn in Chapter~\ref{ch:conclusion}, which also specifies the experiments to be added in FYP-II. Turning to the crop module, the ranking obtained for 19,919 wheat fields is stable and forms as the season progresses. Peer normalisation identifies injected anomalies far better than a rule based on NDVI alone, yet the Isolation Forest fails to outperform the simpler peer-median deviation. Until labels that have been verified become available, no claim is made about accuracy on fields that are truly stressed.
```

## ch10.tex (11 changes)

### line 6
```
- The question behind AgriWatch was a practical one: using only satellite and climate data that are freely available, can abnormal behaviour be picked up early, for desert locusts across a region and for wheat within individual fields? Work in FYP-I began by framing that question as four research questions. The team then reviewed the literature, covering 35 studies and datasets and four related applications, wrote down the requirements and the design for both modules, and checked every data source for itself. The Locust Risk Module was taken further, from design through to results. Attempts to reach the multi-year FAO observation records by the obvious route failed, so the records were obtained instead through the open catalogue. Auditing what arrived exposed several traps in the quality of the data. From those records a gridded dataset was assembled for the Cholistan--Tharparkar box. It holds an anomaly cube with five environmental channels and a mask covering 2001--2020, together with labels at three horizons that take three values: positive, survey-confirmed negative, and unknown. Baselines were arranged as a ladder, and a per-cell LSTM and a ConvLSTM were built alongside them. The automated test suite described in Chapter~\ref{ch:impl} was used to check the implementations, rolling-origin forecasts over the 2019--2020 upsurge provided the evaluation, and a prototype places the forecasts next to the persistence rule and what was in fact recorded.
+ The question behind AgriWatch was a practical one: using only satellite and climate data that are freely available, can abnormal behaviour be picked up early, for desert locusts across a region and for wheat within individual fields? Work in FYP-I began by framing that question as four research questions. The team then reviewed the literature, covering 35 studies and datasets and four related applications, wrote down the requirements and the design for both modules, and checked every data source for itself. The Locust Risk Module was taken further, from design through to results. Attempts to reach the multi-year FAO observation records by the obvious route failed, so the records were obtained instead through the open catalogue. Auditing what arrived exposed several traps in the quality of the data. From those records a gridded dataset was assembled for the Cholistan--Tharparkar box. It holds an anomaly cube with five environmental channels and a mask covering 2001--2020, together with labels at three horizons that take three values: positive, survey-confirmed negative, and unknown. Baselines were arranged as a ladder, and a per-cell LSTM and a ConvLSTM were built alongside them. The automated test suite described in Chapter~\ref{ch:impl} was used to check the implementations, rolling-origin forecasts over the 2019--2020 upsurge provided the evaluation, and a web prototype places the forecasts of R$^*$ next to the persistence rule and what was in fact recorded. A pre-registered follow-up then added three models, more seeds and settings tuned on 2015--2016.
```

### line 13
```
-   \item Open data alone are enough to build a locust dataset specific to Pakistan. Both locust records and absences confirmed by survey, for each year from 2007 to 2026, are available from FAO's open catalogue. There is accordingly no need to invent negative examples, and cells whose status is unknown can simply be left out of training and scoring.
-   \item Where the target is locust presence at any life stage during the 2019--2020 invasion, a random ranking is not clearly improved on by models given only anomalies in vegetation and weather. A rule that uses recent sightings, and has no parameters, does improve on it. That rule is beaten by neither neural model, the per-cell LSTM nor the ConvLSTM. Judged against the criterion for the ConvLSTM that had been fixed beforehand, success has not been achieved (RQ1, for the configurations run).
-   \item On data of this kind, the outcome of one neural run cannot be trusted on its own. Run the same ConvLSTM configuration with three seeds and the PR-AUC values spread by about 0.1. That spread is as large as the difference separating the model from the persistence rule.
-   \item The picture changes when the target is narrowed to the breeding stage. There, neural models using environment only score better than chance, and the per-cell LSTM, in a run with a single seed, scores higher than persistence at 42 and 56 days. Until the run is repeated across more seeds, this should be read as a lead to pursue rather than a finding.
-   \item How the evaluation is designed counts for as much as which model is chosen. Had the persistence baseline, the several seeds, the rolling-origin forecasts and the masked labels not been used together, some results would have been mistaken for successes.
+   \item Open data alone are enough to build a locust dataset for the Cholistan--Tharparkar box, which also covers part of Rajasthan. Both locust records and absences confirmed by survey, for each year from 2007 to 2026, are available from FAO's open catalogue. There is accordingly no need to invent negative examples, and cells whose status is unknown can simply be left out of training and scoring.
+   \item Where the target is locust presence at any life stage during the 2019--2020 invasion, a random ranking is not clearly improved on by models given only anomalies in vegetation and weather. A rule that uses recent sightings, and has no parameters, does improve on it. Networks that must learn the value of the sightings themselves, the per-cell LSTM, the ConvLSTM, the ConvGRU and the U-Net, do not beat that rule, with default or tuned settings. Judged against the criterion for the ConvLSTM that had been fixed beforehand, success has not been achieved (RQ1).
+   \item A ConvLSTM that starts from the persistence map and learns a correction to it, with settings tuned on 2015--2016 (R$^*$), beats persistence at all three horizons under the pre-registered rule (seed-ensemble PR-AUC 0.604, 0.576 and 0.551 against 0.526, 0.470 and 0.430; Holm-corrected $p<0.001$ over 21 comparisons). Its advantage comes mainly from the first half of 2019, it was tested on one outbreak period, and R was chosen for tuning after its 2019--2020 result, so this is evidence for one upsurge, not for quiet years, the breeding stage or operational use.
+   \item On data of this kind, the outcome of one neural run cannot be trusted on its own. Run the same ConvLSTM configuration with three seeds and the PR-AUC values spread by about 0.1. That spread is as large as the difference separating the model from the persistence rule. Judging models by the mean over seeds and by the seed ensemble is necessary, not optional.
+   \item Tuning on a development period can mislead. The settings chosen on 2015--2016 improved R but not the ConvLSTM or the ConvGRU on 2019--2020, because each tuning factor moved the development score by no more than the difference between two seeds.
+   \item The picture changes when the target is narrowed to the breeding stage, which is reported descriptively. There the persistence-residual ConvLSTM leads, neural models using environment only score better than chance, and the per-cell LSTM, in a run with a single seed, scores higher than persistence at 42 and 56 days. Until these runs are repeated, both should be read as leads to pursue rather than findings.
+   \item How the evaluation is designed counts for as much as which model is chosen. Had the persistence baseline, the several seeds, the rolling-origin forecasts, the masked labels and a decision rule written before the runs not been used together, some results would have been mistaken for successes, and the one success that remained would not have been a defined test.
```

### line 38
```
- O2 & Baseline ladder, per-cell LSTM and ConvLSTM implemented & Alternative spatiotemporal models\\ \hline
- O3 & Rolling-origin evaluation run with N1 negatives & N2 and N3 negatives; more seeds; lead time and calibration\\ \hline
+ O2 & Baseline ladder, per-cell LSTM, ConvLSTM and the pre-registered ConvGRU, U-Net and persistence-residual ConvLSTM implemented; R$^*$ beats persistence under the pre-registered rule & Test R$^*$ on other periods and on the breeding stage\\ \hline
+ O3 & Rolling-origin evaluation run with N1 negatives, three or five seeds per neural model and the pre-registered decision rule & N2 and N3 negatives; lead time and calibration; more seeds for the environment-only per-cell LSTM\\ \hline
```

### line 43
```
- O7 & Locust prototype implemented & Integrated dashboard; lead-time comparison\\ \hline
+ O7 & Locust web prototype implemented with R$^*$ & Integrated dashboard; lead-time comparison\\ \hline
```

### line 49
```
- FYP-I met four main challenges, which Section~\ref{sec:challenges} discusses in detail. Data access took more effort than planned: the useful FAO records came from an open catalogue that was found only by inspecting what each download contained, and several data-quality traps in the files had to be audited before any model was designed. Labels were the main bottleneck, because locust labels are presence-only and scarce outside the 2019--2020 upsurge, and verified crop-health labels are not public. Compute was limited to a two-core CPU, so neural runs were made resumable and the main configuration was kept to three seeds. For these reasons some work was left out of FYP-I: the N2 and N3 negative-example ablations, runs with more seeds, alternative spatiotemporal models, the integrated dashboard and any evaluation of the crop module on verified labels. All of these are planned for FYP-II (Section~\ref{sec:fyp2plan}).
+ FYP-I met four main challenges, which Section~\ref{sec:challenges} discusses in detail. Data access took more effort than planned: the useful FAO records came from an open catalogue that was found only by inspecting what each download contained, and several data-quality traps in the files had to be audited before any model was designed. Labels were the main bottleneck, because locust labels are presence-only and scarce outside the 2019--2020 upsurge, and verified crop-health labels are not public. Compute was limited to a two-core CPU, so neural runs were made resumable, and the follow-up was moved to free cloud GPUs. For these reasons some work was left out of FYP-I: the N2 and N3 negative-example ablations, more seeds for the environment-only runs, tests of R$^*$ beyond the 2019--2020 upsurge, the integrated dashboard and any evaluation of the crop module on verified labels. All of these are planned for FYP-II (Section~\ref{sec:fyp2plan}).
```

### line 52
```
- FYP-II is planned as 16 weeks (Figure~\ref{fig:gantt}), and the work divides into three strands. Experiments that FYP-I left unrun are completed for the locust module, and the breeding-stage lead is put to the test. For the crop module, the task is to implement and evaluate. The strands come together in shared work: a single dashboard holding both modules, and a comparison of how early the signal from each module appears.
+ FYP-II is planned as 16 weeks (Figure~\ref{fig:gantt}), and the work divides into three strands. Experiments that FYP-I left unrun are completed for the locust module, the advantage of R$^*$ is tested beyond the 2019--2020 upsurge, and the breeding-stage leads are put to the test. For the crop module, the task is to implement and evaluate. The strands come together in shared work: a single dashboard holding both modules, and a comparison of how early the signal from each module appears.
```

### line 64
```
-   \item More seeds are to be used. For both targets and for both input variants, the ConvLSTM and the per-cell LSTM are to be run with at least five seeds. Comparisons with persistence can then be made on a mean over seeds rather than on a single run. One comparison matters in particular: whether the advantage the per-cell LSTM showed on the breeding-stage target survives.
-   \item As alternative models, a convolutional GRU and a U-Net-style encoder are to be compared with the ConvLSTM on identical inputs, with the choice of models and their configuration settled before any results are looked at. A combination of the persistence rule with a learned model is also to be tried.
+   \item For the robustness of R$^*$, R$^*$ and persistence are to be scored on periods outside 2019--2020 where labels allow, with a report of how often and by how much R$^*$ changes the persistence map and of whether its advantage depends on the first half of 2019. Every new test is written down before it is run, as in Section~\ref{sec:locust_prereg}.
+   \item More seeds are to be used. The environment-only per-cell LSTM is to be run with at least five seeds, to test whether its advantage over persistence on the breeding-stage target holds, and R$^*$ is to be evaluated on the breeding-stage target with its tuned settings, reported descriptively.
```

### line 86
```
+ Table~\ref{tab:milestones} lists the milestones by which progress on these strands will be checked.
```

### line 95
```
- M2 & 6 & Five-seed runs of the locust neural models complete\\ \hline
+ M2 & 6 & Breeding-stage seeds of the locust models complete\\ \hline
```

### line 97
```
- M4 & 9 & Alternative locust models evaluated\\ \hline
+ M4 & 9 & Robustness tests of R$^*$ complete\\ \hline
```

### line 109
```
- This chapter has brought together what FYP-I delivered for AgriWatch. The scope set in Chapter~\ref{ch:vision} was kept: both modules use only free satellite and climate data, and no field equipment was needed. Every one of the seven objectives in Table~\ref{tab:goals_status} has an FYP-I part that was achieved, while the parts that depend on further experiments, verified labels or integration remain for FYP-II. The locust module did not meet its pre-set success criterion against the persistence rule, and the crop module is supported only at evidence tier 1; both outcomes are reported as they are. The plan for FYP-II addresses these gaps directly, and the recommendations above point to the work that could follow it.
+ This chapter has brought together what FYP-I delivered for AgriWatch. The scope set in Chapter~\ref{ch:vision} was kept: both modules use only free satellite and climate data, and no field equipment was needed. Every one of the seven objectives in Table~\ref{tab:goals_status} has an FYP-I part that was achieved, while the parts that depend on further experiments, verified labels or integration remain for FYP-II. The plain ConvLSTM did not meet its pre-set success criterion against the persistence rule, only the pre-registered persistence-residual model beat that rule, and the crop module is supported only at evidence tier 1; all three outcomes are reported as they are. The plan for FYP-II addresses these gaps directly, and the recommendations above point to the work that could follow it.
```

## testmacros.tex (2 changes)

### line 1
```
- \newcommand{\testcount}{75}
- \newcommand{\testresult}{the 52 runs of TC01 to TC45 were run again for this report and all passed, the 12 runs of TC56 to TC67 (crop module) were also run again and all passed, and the 11 runs of TC46 to TC55, which need PyTorch, passed when the whole suite was last run on the training machine in October 2026 (marked with an asterisk).}
+ \newcommand{\testcount}{99}
+ \newcommand{\testresult}{the 87 runs of the locust module (TC01 to TC55 and TC68 to TC81) were run again on 6 December 2026 and all passed, and the 12 runs of TC56 to TC67 (crop module) were also run again and all passed.}
```

### line 4
```
- \newcommand{\rescrop}{Pass}\newcommand{\resnn}{Pass*}\newcommand{\resproto}{Pass*}
+ \newcommand{\rescrop}{Pass}\newcommand{\resnn}{Pass}\newcommand{\resproto}{Pass}
```

## fypbib.bib (3 changes)

### line 51
```
-   howpublished = {Preprint, arXiv:2403.06860 [Online]. Available: \url{https://doi.org/10.48550/arXiv.2403.06860}},
+   howpublished = {arXiv preprint, arXiv:2403.06860 [Online]. Available: \url{https://doi.org/10.48550/arXiv.2403.06860}},
```

### line 147
```
-   howpublished = {Preprint, arXiv:2506.03394 [Online]. Available: \url{https://doi.org/10.48550/arXiv.2506.03394}},
+   howpublished = {arXiv preprint, arXiv:2506.03394 [Online]. Available: \url{https://doi.org/10.48550/arXiv.2506.03394}},
```

### line 609
```
+ @InProceedings{lin2017focal,
+   author    = {T.-Y. Lin and P. Goyal and R. Girshick and K. He and P. Doll{\'a}r},
+   title     = {Focal Loss for Dense Object Detection},
+   booktitle = {Proc. IEEE International Conference on Computer Vision (ICCV)},
+   year      = {2017},
+   pages     = {2980--2988}
+ }
```

## figures_src/gantt2.tex (1 changes)

### line 27
```
-  3/{Locust: alternative models (ConvGRU, U-Net)}/5/9/teal!55,
+  3/{Locust: robustness tests of R$^*$}/5/9/teal!55,
```

## README.txt (2 changes)

### line 29
```
+ UPDATE OF 6 DECEMBER 2026 (R* port into this version; locust text only, crop text unchanged):
+   - Chapter 9: new Section "Locust Module: Pre-Registered Follow-Up" (Tables res_wavec, res_rule, res_rstar,
+     Figure ch9_rule); the tables give mean +- sd for every model run with several seeds; R and R* are in the
+     bars, the period table and the example maps (now five panels, ch9_maps_p1..p5.pdf); assessment, discussion,
+     limitations and conclusion updated for the R* result.
+   - Chapter 5: G, U and R in the model ladder, "Follow-Up Models", "Pre-Registered Follow-Up" (decision rule,
+     Wave C grid), focal loss, training table, experiments, status, design changes and lessons.
+   - Chapter 7: new files, pre-registered models, job runner and decision script, the React web prototype with
+     R* (Figures/proto_webapp.png), test cases TC68-TC81 (81 test cases, 99 runs; locust tests run again on
+     6 Dec 2026). Code of R in Appendix C.
+   - Chapter 10, abstract, executive summary and the FYP-II schedule (figures_src/gantt2.tex) updated.
+     New reference: lin2017focal.
```

### line 44
```
-   from the locust project's output files. Do not edit those numbers by hand; rerun the script.
+   from the locust project's output files (it also reads output/decision_any.csv, written by the project's
+   compare_models.py, and output/tune/ for Wave C). Do not edit those numbers by hand; rerun the script.
```
