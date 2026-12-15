# Machine Learning Theory Reference — From Scratch
**Everything Required to 100% Understand the Indonesian Rice Yield Predictor**

> **How to read this guide:** Every chapter follows the same four-part structure:
> 1. **Plain-English Intuition** (what the idea actually means),
> 2. **The Exact Math** (every formula with every symbol defined),
> 3. **A Tiny Worked Example** (so you can check the arithmetic by hand), and
> 4. **How It Connects to Our Project** (`/home/rian/rice-yield-predictor/`).

---

## Chapter 1 — Supervised Learning, Regression & The Bias–Variance Trade-Off

### 1.1 Dataset Notation $(X, y)$
In **supervised learning**, we give an algorithm historical examples where we already know the answer, so it can learn a rule for predicting new examples.
- We have $n$ observations (rows). In our final dataset (`rice_yield_2018_2023_seasonal.csv`), $n = 204$ ($34$ provinces $\times$ $6$ years).
- Each row $i \in \{1, \dots, n\}$ has $p$ input **features** written as a vector $\mathbf{x}_i = (x_{i1}, x_{i2}, \dots, x_{ip})$. Stacking all $n$ rows gives the **feature matrix** $X \in \mathbb{R}^{n \times p}$.
- Each row has one continuous **target** (label) $y_i \in \mathbb{R}$ (`Yield`, in tons/ha). Because $y_i$ is a continuous real number (not a discrete class like "cat" or "dog"), this problem is **Regression**.

### 1.2 Models, Predictions & Residuals
A regression model is a function $\hat{f}$ learned from data that produces a prediction $\hat{y}_i = \hat{f}(\mathbf{x}_i)$.
The **residual** (error on row $i$) is:
$$e_i = y_i - \hat{y}_i$$
- If actual yield $y_i = 5.75\text{ t/ha}$ and the model predicts $\hat{y}_i = 5.40\text{ t/ha}$, then $e_i = +0.35\text{ t/ha}$ (the model under-predicted by $0.35$).

### 1.3 Loss Functions (How a Model Learns)
Training a model means choosing parameters $\theta$ to minimize a **loss function** $L(y, \hat{y})$ averaged over the training rows:
- **Squared Error Loss ($L_2$):** $L(y_i, \hat{y}_i) = (y_i - \hat{y}_i)^2$. Smooth, differentiable everywhere, and penalizes large errors quadratically (an error of $2.0$ hurts $4\times$ as much as $1.0$, not $2\times$). Used by OLS Linear Regression, CART variance splitting, and our point-estimate `GradientBoostingRegressor`.
- **Absolute Error Loss ($L_1$):** $L(y_i, \hat{y}_i) = |y_i - \hat{y}_i|$. More robust to extreme outliers, and the special case $\alpha = 0.50$ of Quantile Loss (Chapter 10).

### 1.4 Underfitting, Overfitting & The Bias–Variance Decomposition
Suppose the true relationship in nature is $y = f(\mathbf{x}) + \varepsilon$, where $\varepsilon$ is irreducible random noise with mean $0$ and variance $\sigma_\varepsilon^2$. If we repeatedly draw different training sets $D$ and fit $\hat{f}_D(\mathbf{x}_0)$, the expected squared prediction error at a test point $\mathbf{x}_0$ decomposes into three exact terms:
$$\mathbb{E}_D\left[\left(y_0 - \hat{f}_D(\mathbf{x}_0)\right)^2\right] = \underbrace{\left(\mathbb{E}_D[\hat{f}_D(\mathbf{x}_0)] - f(\mathbf{x}_0)\right)^2}_{\text{Bias}^2} + \underbrace{\text{Var}_D\left(\hat{f}_D(\mathbf{x}_0)\right)}_{\text{Variance}} + \underbrace{\sigma_\varepsilon^2}_{\text{Irreducible Noise}}$$
- **High Bias (Underfitting):** The model is too rigid (e.g., fitting a straight line to a sharp curve) and misses real patterns even on training data.
- **High Variance (Overfitting):** The model is too flexible (e.g., an unpruned deep decision tree on $n=136$ rows). It memorizes random noise in the training set and scores poorly on unseen test data.
- **Irreducible Noise ($\sigma_\varepsilon^2$):** Variation caused by unmeasured factors (in our project: fertilizer, irrigation, pests, soil). No algorithm can predict $\sigma_\varepsilon^2$ without measuring those missing variables.

---

## Chapter 2 — Preprocessing, Feature Encoding & Data Leakage

### 2.1 Ratio Target Normalization (`Yield = Production / Harvested_Area`)
Raw `Production` scales with province size (`1.7M ha` in Jawa Timur vs. `557 ha` in DKI Jakarta). Normalizing by `Harvested_Area` creates an **intensive** physical quantity (`tons/ha`) independent of province scale, letting models focus on productivity rather than land area.

### 2.2 One-Hot Encoding (OHE) & Unseen Categories
Machine Learning models operate on numbers, not strings like `"Jawa Barat"`.
- **Why integer encoding (`Aceh=1, Bali=2, ...`) fails:** Linear models and tree splits treat numbers as ordered (`Bali > Aceh`, `Banten = 1.5 * Bali`), inventing fake mathematical relationships between provinces.
- **One-Hot Encoding:** Given $K = 34$ unique provinces, OHE maps category $c$ to a binary vector $\mathbf{z} \in \{0, 1\}^{34}$ where $z_k = 1$ if $c = k$ and $0$ otherwise.
- **What `OneHotEncoder(handle_unknown="ignore")` does:** In our **Spatial Split**, 7 provinces are held out of training completely. When the model sees an unseen province like `"Bali"` at test time, `handle_unknown="ignore"` outputs the **all-zero vector** $\mathbf{z} = (0, 0, \dots, 0)$ instead of crashing. *Crucial consequence:* the model receives zero province-specific baseline information for unseen provinces.

### 2.3 `StandardScaler` ($z$-Score Normalization)
For each numerical feature $x_j$, `StandardScaler` computes the training mean $\mu_j$ and training standard deviation $\sigma_j$, then transforms:
$$z_{ij} = \frac{x_{ij} - \mu_j}{\sigma_j}$$
- **Worked example:** Suppose `Dry_Season_Rainfall` has $\mu = 974.2\text{ mm}$ and $\sigma = 520.0\text{ mm}$. A drought year with $454.2\text{ mm}$ becomes $z = (454.2 - 974.2)/520.0 = -1.00$ (one SD below average).
- **Scale invariance:** Decision trees split via inequalities ($x_j \le t$), which are invariant to monotonic rescaling (`StandardScaler` doesn't change tree splits at all). Linear Regression is sensitive to numerical conditioning and feature scales when interpreting coefficients, so we apply `StandardScaler` inside `ColumnTransformer` uniformly across all pipelines.

### 2.4 Data Leakage & Scikit-Learn `Pipeline`
**Data leakage** occurs when information from outside the training split influences feature preprocessing or model selection.
- *Example of leakage:* Computing $\mu_j, \sigma_j$ on all $204$ rows before splitting into `train` and `test`. Even though the target $y$ wasn't touched, the test distribution leaked into $\mu_j$ and $\sigma_j$.
- **Our fix (`src/train_eval.py`):** Wrapping `ColumnTransformer` (`OneHotEncoder` + `StandardScaler`) and the estimator inside `sklearn.pipeline.Pipeline` guarantees that `.fit(X_train, y_train)` computes $\mu_j, \sigma_j$ and category vocabularies **strictly on `X_train`**, and `.predict(X_test)` applies those frozen training statistics to `X_test`.

---

## Chapter 3 — Linear Regression (OLS & Panel Fixed Effects)

### 3.1 Model Equation & Ordinary Least Squares (OLS)
Linear Regression models the target as a linear combination of features:
$$\hat{y}_i = \beta_0 + \sum_{j=1}^{p} \beta_j x_{ij} = \tilde{\mathbf{x}}_i^\top \boldsymbol{\beta}$$
OLS chooses $\hat{\boldsymbol{\beta}}$ to minimize the **Sum of Squared Errors (SSE)**:
$$\hat{\boldsymbol{\beta}} = \arg\min_{\boldsymbol{\beta}} \sum_{i=1}^{n} (y_i - \tilde{\mathbf{x}}_i^\top \boldsymbol{\beta})^2 = (\tilde{X}^\top \tilde{X})^{-1}\tilde{X}^\top \mathbf{y}$$
*(when $\tilde{X}^\top \tilde{X}$ is invertible; `LinearRegression` uses SVD/pseudoinverse `lstsq` so collinear OHE + intercept columns never crash).*

### 3.2 Why Province OHE Turns Linear Regression Into a Fixed-Effects Panel Model
When `X` contains $34$ province one-hot indicators plus $6$ climate features $\mathbf{c}_{pt}$ for province $p$ in year $t$, the OLS equation is mathematically equivalent to a **Province Fixed-Effects Regression**:
$$\hat{y}_{pt} = \alpha_p + \mathbf{c}_{pt}^\top \boldsymbol{\beta}_{\text{climate}}$$
- Each province $p$ gets its own exact baseline intercept $\alpha_p$ (capturing time-invariant irrigation, soil, and agronomy).
- $\boldsymbol{\beta}_{\text{climate}}$ estimates the shared within-province linear climate slopes.
- **Why it beat trees on our Random (`R² = 0.9152`) and Temporal (`R² = 0.7976`) splits:** Because `91.2%` of yield variance is between provinces ($\alpha_p$), an additive intercept per province fits $n = 68\text{–}170$ rows cleanly without needing to recursively split the data 34 times.

---

## Chapter 4 — Decision Trees (CART Regression Trees)

### 4.1 Feature-Space Partitioning & Leaf Prediction
A **CART** (Classification and Regression Tree) recursively divides the feature space into $M$ non-overlapping rectangular regions (leaves) $R_1, R_2, \dots, R_M$. Inside leaf $R_m$, the prediction is simply the sample mean of training targets in that leaf:
$$\hat{c}_m = \frac{1}{|R_m|} \sum_{i \in R_m} y_i$$

### 4.2 Greedy Splitting by Variance Reduction ($\Delta I$)
At each node containing dataset $S$ of size $N_S$, CART searches every feature $j$ and threshold $t$ to split $S$ into $S_L = \{i \in S : x_{ij} \le t\}$ and $S_R = \{i \in S : x_{ij} > t\}$. Defining node impurity as mean squared error (variance) $I(S) = \frac{1}{N_S}\sum_{i \in S}(y_i - \bar{y}_S)^2$, CART chooses $(j^*, t^*)$ maximizing **impurity reduction**:
$$\Delta I(j, t) = I(S) - \left(\frac{N_L}{N_S} I(S_L) + \frac{N_R}{N_S} I(S_R)\right)$$

### 4.3 Worked 4-Row Hand Calculation
Suppose a node $S$ has $4$ rows sorted by `Dry_Season_Rainfall` ($x$):
- $(x=500, y=3.0)$, $(x=600, y=3.2)$, $(x=1200, y=5.0)$, $(x=1400, y=5.2)$.
- Overall mean $\bar{y}_S = 4.10$. Total variance $I(S) = \frac{1}{4}[(-1.1)^2 + (-0.9)^2 + (0.9)^2 + (1.1)^2] = \frac{4.04}{4} = 1.01$.
- Try split $t = 900$:
  - $S_L = \{3.0, 3.2\}$, $\bar{y}_L = 3.1$, $I(S_L) = \frac{1}{2}[(-0.1)^2 + (0.1)^2] = 0.01$.
  - $S_R = \{5.0, 5.2\}$, $\bar{y}_R = 5.1$, $I(S_R) = 0.01$.
  - Weighted child impurity $= \frac{2}{4}(0.01) + \frac{2}{4}(0.01) = 0.01$.
  - **Impurity reduction:** $\Delta I = 1.01 - 0.01 = \mathbf{1.00}$ (99% of variance explained by one split!).

### 4.4 Tree Regularization & Extrapolation Limit
- **`max_depth`:** Caps longest root-to-leaf path; prevents memorizing noise.
- **`min_samples_leaf`:** Forces every leaf to contain at least $k$ training rows.
- **No extrapolation:** Because every prediction $\hat{c}_m$ is an average of training targets in $R_m$, a tree **can never predict outside $[\min(y_{\text{train}}), \max(y_{\text{train}})]$**—even if temperature rises to $45\text{ °C}$.

---

## Chapter 5 — Random Forest (Bagging & Variance Reduction)

### 5.1 Bootstrap Aggregating (Bagging)
A single deep decision tree has low bias but **high variance** (changing 5 rows can change the root split and the entire tree). **Bagging** draws $B$ bootstrap samples of size $n$ *with replacement* from the training set, trains one tree $T_b$ on each sample, and averages them:
$$\hat{f}_{\text{RF}}(\mathbf{x}) = \frac{1}{B} \sum_{b=1}^{B} T_b(\mathbf{x})$$
- **The $63.2\%$ rule:** In a bootstrap draw of size $n$, the probability a specific row is *never* picked is $(1 - \frac{1}{n})^n \approx e^{-1} \approx 0.368$, so each tree sees $\sim 63.2\%$ unique training rows.

### 5.2 Variance Reduction Math & Feature Subsampling
If $B$ trees each have variance $\sigma^2$ and pairwise correlation $\rho \in [0, 1]$, the variance of their average is:
$$\text{Var}\left(\frac{1}{B}\sum_{b=1}^{B} T_b(\mathbf{x})\right) = \rho\sigma^2 + \frac{1 - \rho}{B}\sigma^2$$
- As $B \to \infty$, the second term vanishes, leaving $\rho\sigma^2$.
- **Why Random Forest subsamples features (`max_features`):** If one strong feature (like `Province = Bali`) always dominates the root split, every bagged tree looks similar ($\rho$ stays high). Sampling random subsets of features at each split decorrelates the trees (lowers $\rho$), shrinking ensemble variance.
- **Why RF struggled on our temporal splits (`R² = 0.3606`):** With 34 sparse one-hot province columns and only $n = 68\text{–}136$ rows in early windows, each tree split isolates one province at a time, starving leaves of samples.

---

## Chapter 6 — Gradient Boosting (Sequential Additive Modeling)

### 6.1 Stagewise Additive Model
While Random Forest builds deep trees in **parallel** to reduce *variance*, **Gradient Boosting** builds shallow trees ($d = 2\text{ or }3$) **sequentially** to reduce *bias*:
$$F_0(\mathbf{x}) = \bar{y}, \qquad F_m(\mathbf{x}) = F_{m-1}(\mathbf{x}) + \eta \, h_m(\mathbf{x}) \quad \text{for } m = 1, \dots, M$$
where $\eta \in (0, 1]$ is the `learning_rate` (shrinkage) and $h_m(\mathbf{x})$ is a small regression tree.

### 6.2 Why Fitting Residuals = Gradient Descent in Function Space
At step $m$, we want $h_m(\mathbf{x}_i)$ to point in the direction that decreases total training loss $\sum_i L(y_i, F(\mathbf{x}_i))$ fastest—the **negative gradient** (pseudo-residual):
$$r_{im} = -\left[\frac{\partial L(y_i, F(\mathbf{x}_i))}{\partial F(\mathbf{x}_i)}\right]_{F = F_{m-1}}$$
For Squared Error Loss $L(y, F) = \frac{1}{2}(y - F)^2$, taking the derivative gives:
$$-\frac{\partial}{\partial F}\left[\frac{1}{2}(y_i - F)^2\right] = y_i - F_{m-1}(\mathbf{x}_i)$$
So for squared error, **the negative gradient is literally the residual**! Each new tree $h_m$ is simply trained to predict the leftover errors $r_{im} = y_i - F_{m-1}(\mathbf{x}_i)$ of the ensemble so far.

### 6.3 Worked 2-Iteration Numerical Example
Suppose $y_1 = 5.60$ and $F_0 = \bar{y} = 4.50$, with $\eta = 0.05$:
1. **Iteration 1:** Residual $r_{11} = 5.60 - 4.50 = +1.10$. Suppose tree $h_1$ puts row 1 in a leaf predicting $+1.00$. Update: $F_1 = 4.50 + 0.05(1.00) = 4.55$.
2. **Iteration 2:** New residual $r_{12} = 5.60 - 4.55 = +1.05$. Tree $h_2$ predicts $+0.90$. Update: $F_2 = 4.55 + 0.05(0.90) = 4.595$.
Repeating this for $M = 50$ shallow trees (`max_depth = 3`, `learning_rate = 0.05` in our `best_model.joblib`) slowly and smoothly sculpts the prediction without wildly overfitting single rows.

### 6.4 Random Forest vs. Gradient Boosting Comparison
| Property | Random Forest | Gradient Boosting |
| :--- | :--- | :--- |
| **Tree Construction** | Independent, in parallel | Sequential, each fixes prior errors |
| **Typical Tree Depth** | Deep (`max_depth = None` or `10`) | Shallow (`max_depth = 2` or `3`) |
| **Primary Effect** | Reduces **Variance** via averaging | Reduces **Bias** via residual fitting |
| **Key Shrinkage Hyperparameter** | None (`1/B` equal weights) | `learning_rate` ($\eta$) vs. `n_estimators` ($M$) |
| **Our 2023 Holdout $R^2$** | `0.6774` | **`0.6822`** (Selected best tree model) |

---

## Chapter 7 — Regression Evaluation Metrics & Variance Decomposition

### 7.1 Exact Formulas (`MAE`, `RMSE`, `R²`)
Given test targets $y_1, \dots, y_m$ and predictions $\hat{y}_1, \dots, \hat{y}_m$ with test mean $\bar{y}_{\text{test}}$:
$$\text{MAE} = \frac{1}{m}\sum_{i=1}^{m} |y_i - \hat{y}_i|, \qquad \text{RMSE} = \sqrt{\frac{1}{m}\sum_{i=1}^{m} (y_i - \hat{y}_i)^2}$$
$$R^2 = 1 - \frac{\text{SSE}}{\text{SST}} = 1 - \frac{\sum_{i=1}^{m}(y_i - \hat{y}_i)^2}{\sum_{i=1}^{m}(y_i - \bar{y}_{\text{test}})^2}$$
- **Why $\text{RMSE} \ge \text{MAE}$ always:** By Cauchy–Schwarz / Jensen's inequality, $(\frac{1}{m}\sum |e_i|)^2 \le \frac{1}{m}\sum e_i^2$. Equality holds only if every error has the exact same magnitude; large outlier errors push $\text{RMSE}$ much higher than $\text{MAE}$.
- **How $R^2$ can be negative:** Unlike correlation squared ($r^2 \in [0, 1]$), out-of-sample $R^2$ compares your model's error $\text{SSE}$ to the variance $\text{SST}$ around the test mean. Whenever $\text{SSE} > \text{SST}$—such as predicting unseen provinces in our Spatial Split (`GB R² = -0.1719`)—$R^2 < 0$, meaning the model performs worse than a constant prediction $\hat{y}_i = \bar{y}_{\text{test}}$.

### 7.2 ANOVA Variance Decomposition (Why `91.2%` Is Between Provinces)
Total sum of squares across all $34$ provinces ($p$) and $6$ years ($t$) splits orthogonally into **between-province** and **within-province** components:
$$\underbrace{\sum_{p}\sum_{t}(y_{pt} - \bar{y})^2}_{\text{SST (100\%)}} = \underbrace{\sum_{p} 6(\bar{y}_p - \bar{y})^2}_{\text{SS}_{\text{between}}\text{ (91.2\%)}} + \underbrace{\sum_{p}\sum_{t}(y_{pt} - \bar{y}_p)^2}_{\text{SS}_{\text{within}}\text{ (8.8\%)}}$$
This exact identity explains why province baselines dominate `R²` and why a simple province-mean baseline already scores `0.85–0.91` without using any weather data.

---

## Chapter 8 — Validation Theory, Spatio-Temporal Splits & Nested CV

### 8.1 Breaking the i.i.d. Assumption
Classical train-test splits assume rows are **independent and identically distributed (i.i.d.)**. Agricultural panel data violates i.i.d. in two ways:
1. **Temporal autocorrelation:** Adjacent years share multi-year trends and irrigation baselines.
2. **Spatial clustering:** Observations from the same province share soil, infrastructure, and baseline yield.

### 8.2 Our Three Validation Protocols (`src/splits.py`)
1. **Stratified Random Split:** Holds out exactly $1$ of $6$ years per province ($34$ test / $170$ train) so every province appears in both train and test.
2. **Expanding-Window Walk-Forward CV:** Trains on $[2018..\text{year}-1]$ and tests on $\text{year}$ for $\text{year} \in \{2020, 2021, 2022, 2023\}$, strictly respecting causality (never predicting the past from the future).
3. **Stratified Spatial Split:** Splits on **unique provinces** ($27$ train / $7$ test, stratified by `Island_Region`) across 3 seeds (`42, 123, 456`) so zero rows from a test province ever appear in training.

### 8.3 Nested 5-Fold Cross-Validation (`GridSearchCV`)
If we evaluate 18 hyperparameter combinations directly on the test split and report the best score, we introduce **selection optimism**. In **Nested CV**:
- **Outer loop:** Splits `(Train, Test)` (e.g., `2018–2022` vs. `2023`).
- **Inner loop (`cv=5` inside `Train`):** Splits `Train` into 5 folds, evaluates every grid point on the 5 validation folds, picks $\theta^* = \arg\max_\theta \overline{R^2}_{\text{cv}}(\theta)$, refits on all of `Train`, and scores **once** on `Test`.

---

## Chapter 9 — Explainability: Impurity (MDI) vs. Permutation Importance

### 9.1 Mean Decrease in Impurity (MDI / Gini)
For a tree ensemble, **Impurity Importance** sums the weighted variance reduction $N_S \Delta I$ across every split node using feature $j$, averaged over all trees and normalized to sum to $1.0$.
- *Weakness:* Computed strictly on **training** data, biased toward continuous/high-cardinality features, and splits credit arbitrarily among correlated predictors.

### 9.2 Permutation Importance (`n_repeats=30` on Held-Out Test Set)
Given a fitted pipeline $\hat{f}$ and untouched test set $(X_{\text{test}}, \mathbf{y}_{\text{test}})$:
1. Compute baseline test score $s_0 = R^2(\mathbf{y}_{\text{test}}, \hat{f}(X_{\text{test}}))$.
2. For feature $j$ and repeat $k \in \{1, \dots, 30\}$: randomly permute column $j$ in $X_{\text{test}}$ to create $\tilde{X}_{\text{test}}^{(j, k)}$ (breaking the relationship between feature $j$ and $\mathbf{y}$ while keeping the marginal distribution intact), and compute $s_{j,k} = R^2(\mathbf{y}_{\text{test}}, \hat{f}(\tilde{X}_{\text{test}}^{(j, k)}))$.
3. Importance is the mean drop:
$$\text{PI}_j = s_0 - \frac{1}{30}\sum_{k=1}^{30} s_{j,k}$$
- **Why we pass the raw `Pipeline`:** Permuting `Province` before OHE gives one single importance score for `Province` rather than 34 fragmented dummy scores.
- **Caveat:** If a climate feature correlates strongly with geography (e.g., Java has drier May–Oct seasons than Kalimantan), permuting it on a shallow tree model still reflects some cross-province proxy signal in addition to within-province climate sensitivity.

---

## Chapter 10 — Uncertainty: Quantile Regression & Prediction Intervals

### 10.1 Confidence Interval vs. Prediction Interval
- **Confidence Interval:** Uncertainty around the *average* expected yield $\mathbb{E}[y \mid \mathbf{x}]$.
- **Prediction Interval (90%):** Range $[q_{0.05}(\mathbf{x}), q_{0.95}(\mathbf{x})]$ expected to contain a **new single observation** $y_{\text{new}}$ with $90\%$ probability—wider because it includes both model uncertainty and irreducible noise $\varepsilon$.

### 10.2 Pinball (Quantile) Loss
To predict the $\alpha$-th quantile ($0 < \alpha < 1$), we replace squared error with the asymmetric **Pinball Loss**:
$$L_\alpha(y, \hat{y}) = \max\Big(\alpha(y - \hat{y}), \; (\alpha - 1)(y - \hat{y})\Big) = \begin{cases} \alpha (y - \hat{y}) & \text{if } y \ge \hat{y} \text{ (under-prediction)} \\ (1 - \alpha)(\hat{y} - y) & \text{if } y < \hat{y} \text{ (over-prediction)} \end{cases}$$
- **Worked intuition for $\alpha = 0.95$ (`gb_quantile_95.joblib`):** Under-predicting ($y > \hat{y}$) costs $0.95$ per unit, while over-predicting costs only $0.05$—$19\times$ more penalty for being too low! So the optimizer pushes $\hat{y}$ upward until $95\%$ of training observations lie below it.
- **Worked intuition for $\alpha = 0.05$ (`gb_quantile_05.joblib`):** Over-predicting costs $0.95$ while under-predicting costs $0.05$, pushing $\hat{y}$ down until only $5\%$ lie below it.
- **Quantile crossing safeguard (`app.py`):** Because the 5th, 50th/mean, and 95th models are fit independently, on sparse data a quantile prediction can occasionally cross the point estimate. `app.py` enforces `pi_low = min(q05, pred)` and `pi_high = max(q95, pred)`.

---

## Chapter 11 — Bonus Statistical Concepts From Our Audit

### 11.1 Samuelson's Inequality (Why `±3 SD` Never Fires on $n = 6$)
For *any* sample of $n$ numbers $x_1, \dots, x_n$ with sample mean $\bar{x}$ and sample standard deviation $s$ (`ddof=1`), **Samuelson's inequality** proves the maximum possible absolute z-score is strictly bounded:
$$|z_i| = \frac{|x_i - \bar{x}|}{s} \le \frac{n - 1}{\sqrt{n}}$$
When $n = 6$ years per province, $\frac{6 - 1}{\sqrt{6}} = \frac{5}{2.4495} = \mathbf{2.0412}$. Therefore, no data point in a 6-year sample can *ever* exceed $2.041$ sample standard deviations—making a per-province `±3 SD` rule mathematically impossible to trigger.

### 11.2 Correlation vs. Causation (Confounding)
A statistical association between `Dry_Season_Rainfall` and `Yield` across provinces can arise from **confounding**:
$$\text{Geography / Infrastructure (Confounder)} \longrightarrow \text{Both Yield and Local Climate}$$
Java and Bali happen to have both drier May–October seasons *and* dense irrigation/fertilizer infrastructure. Separating true causal drought impact from geographic confounding requires either **within-province fixed effects** (comparing a province only to itself across wet vs. dry years) or much longer district-level panels.
