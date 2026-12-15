"""Generate ML_Theory_Reference.pdf — a complete from-scratch ML theory textbook."""

from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

OUT_PDF = Path(__file__).resolve().parent / "ML_Theory_Reference.pdf"

MARGIN = 18 * mm
USABLE_W = A4[0] - 2 * MARGIN

SLATE_900 = colors.HexColor("#0F172A")
SLATE_700 = colors.HexColor("#334155")
SLATE_500 = colors.HexColor("#64748B")
SLATE_300 = colors.HexColor("#CBD5E1")
SLATE_50 = colors.HexColor("#F8FAFC")

GREEN_900 = colors.HexColor("#14532D")
GREEN_800 = colors.HexColor("#166534")
GREEN_200 = colors.HexColor("#BBF7D0")
GREEN_100 = colors.HexColor("#DCFCE7")
GREEN_50 = colors.HexColor("#F0FDF4")

SKY_700 = colors.HexColor("#0369A1")
SKY_200 = colors.HexColor("#BAE6FD")
SKY_50 = colors.HexColor("#F0F9FF")

AMBER_700 = colors.HexColor("#B45309")
AMBER_200 = colors.HexColor("#FDE68A")
AMBER_50 = colors.HexColor("#FFFBEB")


def _build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Title"],
            fontName="Helvetica-Bold",
            fontSize=18.5,
            leading=22.5,
            textColor=GREEN_900,
            spaceAfter=4,
            alignment=0,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.8,
            leading=13.5,
            textColor=SLATE_700,
            spaceAfter=6,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.4,
            leading=11.8,
            textColor=SLATE_500,
        ),
        "h2": ParagraphStyle(
            "H2",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=12.6,
            leading=16.5,
            textColor=GREEN_800,
            spaceBefore=12,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "h3": ParagraphStyle(
            "H3",
            parent=base["Heading3"],
            fontName="Helvetica-Bold",
            fontSize=10.2,
            leading=13.6,
            textColor=SKY_700,
            spaceBefore=7,
            spaceAfter=2.5,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "Body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.3,
            leading=13.3,
            textColor=SLATE_900,
            spaceAfter=4.5,
        ),
        "bullet": ParagraphStyle(
            "Bullet",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.1,
            leading=12.9,
            textColor=SLATE_900,
            spaceAfter=2,
        ),
        "formula": ParagraphStyle(
            "Formula",
            fontName="Courier-Bold",
            fontSize=8.7,
            leading=12,
            textColor=SLATE_900,
        ),
        "callout_title": ParagraphStyle(
            "CalloutTitle",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.5,
            leading=12.5,
            textColor=SLATE_900,
            spaceAfter=3,
        ),
        "th": ParagraphStyle(
            "TH",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.3,
            leading=11,
            textColor=colors.white,
        ),
        "td": ParagraphStyle(
            "TD",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.2,
            leading=10.9,
            textColor=SLATE_900,
        ),
    }


def _draw_chrome(canvas, doc) -> None:
    canvas.saveState()
    if doc.page > 1:
        canvas.setStrokeColor(SLATE_300)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, A4[1] - 13 * mm, A4[0] - MARGIN, A4[1] - 13 * mm)
    canvas.setStrokeColor(SLATE_300)
    canvas.setLineWidth(0.5)
    canvas.line(MARGIN, 13 * mm, A4[0] - MARGIN, 13 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SLATE_500)
    canvas.drawString(MARGIN, 9 * mm, "ML Theory Reference (From Scratch) — Indonesian Rice Yield Predictor")
    canvas.drawRightString(A4[0] - MARGIN, 9 * mm, f"Page {doc.page}")
    canvas.restoreState()


def _h2(text: str, styles: dict[str, ParagraphStyle]) -> list:
    return [
        Paragraph(text, styles["h2"]),
        HRFlowable(width="100%", thickness=1.1, color=GREEN_100, spaceBefore=0, spaceAfter=5),
    ]


def _bullets(items: list[str], styles: dict[str, ParagraphStyle]) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(item, styles["bullet"]), leftIndent=14) for item in items],
        bulletType="bullet",
        bulletFontName="Helvetica",
        bulletFontSize=8.8,
        bulletColor=GREEN_800,
        spaceBefore=2,
        spaceAfter=4,
    )


def _formula_box(lines: list[str], styles: dict[str, ParagraphStyle]) -> KeepTogether:
    inner = [Paragraph(ln, styles["formula"]) for ln in lines]
    tbl = Table([[inner]], colWidths=[USABLE_W])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), SLATE_50),
                ("BOX", (0, 0), (-1, -1), 0.7, SLATE_300),
                ("LINEBEFORE", (0, 0), (0, -1), 3.0, SKY_700),
                ("TOPPADDING", (0, 0), (-1, -1), 6.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6.5),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return KeepTogether([Spacer(1, 2), tbl, Spacer(1, 5)])


def _callout(
    title: str,
    body_flowables: list,
    styles: dict[str, ParagraphStyle],
    accent_color=GREEN_800,
    bg_color=GREEN_50,
    border_color=GREEN_200,
) -> KeepTogether:
    inner = [Paragraph(title, styles["callout_title"]), *body_flowables]
    tbl = Table([[inner]], colWidths=[USABLE_W])
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), bg_color),
                ("BOX", (0, 0), (-1, -1), 0.7, border_color),
                ("LINEBEFORE", (0, 0), (0, -1), 3.5, accent_color),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 10),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ]
        )
    )
    return KeepTogether([Spacer(1, 2), tbl, Spacer(1, 5)])


def _styled_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    styles: dict[str, ParagraphStyle],
) -> KeepTogether:
    data = [[Paragraph(h, styles["th"]) for h in headers]]
    for row in rows:
        data.append([Paragraph(cell, styles["td"]) for cell in row])
    tbl = Table(data, colWidths=col_widths, repeatRows=1)
    ts = [
        ("BACKGROUND", (0, 0), (-1, 0), GREEN_800),
        ("GRID", (0, 0), (-1, -1), 0.5, SLATE_300),
        ("TOPPADDING", (0, 0), (-1, -1), 4.6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4.6),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    for r_idx in range(1, len(data)):
        if r_idx % 2 == 0:
            ts.append(("BACKGROUND", (0, r_idx), (-1, r_idx), SLATE_50))
    tbl.setStyle(TableStyle(ts))
    return KeepTogether([Spacer(1, 2), tbl, Spacer(1, 5.5)])


def build_pdf() -> None:
    styles = _build_styles()
    doc = SimpleDocTemplate(
        str(OUT_PDF),
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title="Machine Learning Theory Reference — Indonesian Rice Yield Predictor",
    )
    story = []

    # Cover Banner
    cover_tbl = Table(
        [
            [
                [
                    Paragraph("Machine Learning Theory Reference (From Scratch)", styles["cover_title"]),
                    Paragraph(
                        "Every Mathematical &amp; Statistical Concept Required to 100% Understand the "
                        "Indonesian Rice Yield Predictor — Intuition, Exact Equations, Worked Examples &amp; Code Links",
                        styles["cover_sub"],
                    ),
                    Paragraph(
                        "Companion Textbook to <font name='Courier'>/home/rian/rice-yield-predictor/</font> &nbsp;|&nbsp; "
                        "11 Chapters: Supervised Regression through Quantile Intervals &amp; Samuelson's Inequality",
                        styles["cover_meta"],
                    ),
                ]
            ]
        ],
        colWidths=[USABLE_W],
    )
    cover_tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), GREEN_50),
                ("BOX", (0, 0), (-1, -1), 1.0, GREEN_200),
                ("LINEBEFORE", (0, 0), (0, -1), 5.0, GREEN_800),
                ("TOPPADDING", (0, 0), (-1, -1), 11),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 11),
                ("LEFTPADDING", (0, 0), (-1, -1), 13),
                ("RIGHTPADDING", (0, 0), (-1, -1), 13),
            ]
        )
    )
    story.append(cover_tbl)
    story.append(Spacer(1, 5))

    # =========================================================================
    # CHAPTER 1
    # =========================================================================
    story.extend(_h2("Chapter 1 — Supervised Learning, Regression &amp; Bias–Variance Trade-Off", styles))
    story.append(
        Paragraph(
            "In <b>supervised learning</b>, we give an algorithm historical examples where the outcome is already known "
            "so it can learn a rule for predicting new cases. We have <b>n = 204</b> rows (34 provinces &times; 6 years). "
            "Each row <i>i</i> has an input vector <b>x<sub>i</sub></b> (stacked into matrix <b>X</b>) and one continuous "
            "output <b>y<sub>i</sub></b> (Yield in tons/ha). Because <b>y<sub>i</sub></b> is a continuous number rather "
            "than a category, the task is <b>Regression</b>.",
            styles["body"],
        )
    )
    story.append(
        _formula_box(
            [
                "Residual (error on row i):   e_i = y_i - y_hat_i",
                "Squared Error Loss (L2):     L(y_i, y_hat_i) = (y_i - y_hat_i)^2",
                "Absolute Error Loss (L1):    L(y_i, y_hat_i) = |y_i - y_hat_i|",
                "Expected Test Error:         E[(y_0 - f_hat(x_0))^2] = Bias^2 + Variance + Noise",
            ],
            styles,
        )
    )
    story.append(
        _bullets(
            [
                "<b>High Bias (Underfitting):</b> Model is too rigid (e.g., straight line on a curved relationship) and misses real patterns even on training data.",
                "<b>High Variance (Overfitting):</b> Model is too flexible (e.g., an unpruned deep tree on n=136 rows) and memorizes random training noise.",
                "<b>Irreducible Noise:</b> Variation from unmeasured variables (fertilizer, irrigation, pests) that no algorithm can predict from climate alone.",
            ],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 2
    # =========================================================================
    story.extend(_h2("Chapter 2 — Preprocessing, Feature Encoding &amp; Data Leakage", styles))
    story.append(
        _bullets(
            [
                "<b>Ratio Target Normalization:</b> Dividing <font name='Courier'>Yield = Production / Harvested_Area</font> turns total tonnage (dominated by province size) into intensive productivity (tons/ha, 2.65–7.28).",
                "<b>One-Hot Encoding (OHE):</b> Converts 34 text province names into 34 binary 1/0 columns. Numbering provinces 1..34 would invent fake ordering. Using <font name='Courier'>handle_unknown=\"ignore\"</font> outputs an all-zero vector [0, 0, ..., 0] for unseen provinces in Spatial splits instead of crashing.",
                "<b>StandardScaler (z-score):</b> Rescales each numerical feature using training mean mu_j and training SD sigma_j: <font name='Courier'>z_ij = (x_ij - mu_j) / sigma_j</font>. Trees are invariant to scaling, but Linear Regression benefits from uniform scaling.",
            ],
            styles,
        )
    )
    story.append(
        _callout(
            "Data Leakage & Scikit-Learn Pipelines",
            [
                Paragraph(
                    "<b>Data leakage</b> happens when test-set information influences preprocessing or tuning before "
                    "evaluation (e.g., computing mu_j and sigma_j on all 204 rows before splitting). Wrapping "
                    "<font name='Courier'>ColumnTransformer</font> and the model inside "
                    "<font name='Courier'>sklearn.pipeline.Pipeline</font> forces encoding and scaling to fit "
                    "<b>strictly on training rows</b> in every split.",
                    styles["body"],
                )
            ],
            styles,
            accent_color=SKY_700,
            bg_color=SKY_50,
            border_color=SKY_200,
        )
    )

    # =========================================================================
    # CHAPTER 3
    # =========================================================================
    story.extend(_h2("Chapter 3 — Linear Regression (OLS &amp; Panel Fixed Effects)", styles))
    story.append(
        Paragraph(
            "Ordinary Least Squares (OLS) fits a linear combination of inputs by minimizing the Sum of Squared Errors (SSE). "
            "When <b>X</b> contains 34 province one-hot indicators plus 6 climate features <b>c<sub>pt</sub></b>, OLS "
            "becomes mathematically identical to a <b>Province Fixed-Effects Panel Model</b>:",
            styles["body"],
        )
    )
    story.append(
        _formula_box(
            [
                "OLS Objective:     min_beta  sum_i (y_i - x_i^T * beta)^2",
                "Normal Equation:   beta_hat = (X^T * X)^(-1) * X^T * y   (solved via SVD)",
                "Panel Equivalence: y_hat_{p,t} = alpha_p + c_{p,t}^T * beta_climate",
            ],
            styles,
        )
    )
    story.append(
        Paragraph(
            "Each province <i>p</i> receives its own exact baseline intercept <b>alpha<sub>p</sub></b> (capturing "
            "soil, irrigation, and infrastructure), while <b>beta<sub>climate</sub></b> captures shared linear climate "
            "slopes. Because 91.2% of yield variance is between provinces, this clean additive structure beat trees on "
            "Random (R<sup>2</sup>=0.9152) and Temporal (R<sup>2</sup>=0.7976) splits.",
            styles["body"],
        )
    )

    # =========================================================================
    # CHAPTER 4
    # =========================================================================
    story.extend(_h2("Chapter 4 — Decision Trees (CART Regression Trees)", styles))
    story.append(
        Paragraph(
            "A <b>CART Regression Tree</b> partitions feature space into non-overlapping boxes (leaves) <i>R<sub>m</sub></i> "
            "and predicts the training sample mean inside each leaf. At every node <i>S</i>, CART greedily tests every "
            "feature <i>j</i> and threshold <i>t</i> to maximize variance (impurity) reduction:",
            styles["body"],
        )
    )
    story.append(
        _formula_box(
            [
                "Node Impurity (Variance):  I(S) = (1 / N_S) * sum_{i in S} (y_i - y_bar_S)^2",
                "Impurity Reduction:        Delta_I(j, t) = I(S) - [(N_L/N_S)*I(S_L) + (N_R/N_S)*I(S_R)]",
                "Leaf Prediction:           c_hat_m = mean(y_i for i in R_m)",
            ],
            styles,
        )
    )
    story.append(
        _callout(
            "Worked 4-Row Hand Calculation",
            [
                Paragraph(
                    "Suppose a node has 4 rows sorted by Dry_Season_Rainfall: (500, y=3.0), (600, y=3.2), "
                    "(1200, y=5.0), (1400, y=5.2). Parent mean = 4.10, I(S) = 1.01. Splitting at t = 900 gives "
                    "left leaf {3.0, 3.2} (I=0.01) and right leaf {5.0, 5.2} (I=0.01). Child weighted impurity = "
                    "0.5(0.01) + 0.5(0.01) = 0.01, so <b>Delta_I = 1.01 - 0.01 = 1.00</b>. Note that because leaves "
                    "output training averages, trees <b>cannot extrapolate</b> outside [min(y_train), max(y_train)].",
                    styles["body"],
                )
            ],
            styles,
            accent_color=AMBER_700,
            bg_color=AMBER_50,
            border_color=AMBER_200,
        )
    )

    # =========================================================================
    # CHAPTER 5
    # =========================================================================
    story.extend(_h2("Chapter 5 — Random Forest (Bagging &amp; Variance Reduction)", styles))
    story.append(
        Paragraph(
            "A single deep tree has high variance. <b>Random Forest</b> trains <i>B</i> deep trees on bootstrap samples "
            "(sampling <i>n</i> rows with replacement, capturing ~63.2% unique rows per tree because "
            "(1 - 1/n)<sup>n</sup> &rarr; e<sup>-1</sup> = 0.368) and averages their outputs. To stop one strong feature "
            "from making all trees identical (high correlation <i>rho</i>), Random Forest also samples random feature "
            "subsets at each split:",
            styles["body"],
        )
    )
    story.append(
        _formula_box(
            [
                "Ensemble Prediction:  f_RF(x) = (1 / B) * sum_{b=1..B} T_b(x)",
                "Ensemble Variance:    Var(f_RF) = rho * sigma^2 + ((1 - rho) / B) * sigma^2",
            ],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 6
    # =========================================================================
    story.extend(_h2("Chapter 6 — Gradient Boosting (Sequential Additive Modeling)", styles))
    story.append(
        Paragraph(
            "Instead of independent deep trees, <b>Gradient Boosting</b> builds shallow trees (depth 2–3) "
            "<b>sequentially</b>. Each new tree <i>h<sub>m</sub></i> is scaled by learning rate <i>eta</i> and fits the "
            "negative gradient of the loss function—which for Squared Error Loss is literally the <b>residual</b>:",
            styles["body"],
        )
    )
    story.append(
        _formula_box(
            [
                "Additive Model:   F_0(x) = y_bar,    F_m(x) = F_{m-1}(x) + eta * h_m(x)",
                "Pseudo-Residual:  r_{i,m} = -dL(y_i, F)/dF |_{F=F_{m-1}} = y_i - F_{m-1}(x_i)  (for L2 loss)",
            ],
            styles,
        )
    )
    story.append(
        _callout(
            "Worked 2-Iteration Example (eta = 0.05, actual y = 5.60, F_0 = 4.50)",
            [
                Paragraph(
                    "<b>Step 1:</b> Residual r_1 = 5.60 - 4.50 = +1.10. Tree h_1 predicts +1.00. "
                    "F_1 = 4.50 + 0.05(1.00) = <b>4.550</b>.<br/>"
                    "<b>Step 2:</b> Residual r_2 = 5.60 - 4.550 = +1.05. Tree h_2 predicts +0.90. "
                    "F_2 = 4.550 + 0.05(0.90) = <b>4.595</b>. Repeating for 50 trees (<font name='Courier'>max_depth=3</font>) "
                    "gently refines predictions without memorizing single-row noise.",
                    styles["body"],
                )
            ],
            styles,
        )
    )
    story.append(
        _styled_table(
            ["Property", "Random Forest", "Gradient Boosting"],
            [
                ["<b>Tree Construction</b>", "Independent, in parallel", "Sequential (each fixes prior residuals)"],
                ["<b>Typical Depth</b>", "Deep (max_depth = None or 10)", "Shallow (max_depth = 2 or 3)"],
                ["<b>Primary Mechanism</b>", "Reduces Variance via averaging", "Reduces Bias via residual steps"],
                ["<b>Our 2023 Holdout R²</b>", "0.6774", "<b>0.6822</b> (Selected model)"],
            ],
            [USABLE_W * 0.26, USABLE_W * 0.37, USABLE_W * 0.37],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 7
    # =========================================================================
    story.extend(_h2("Chapter 7 — Evaluation Metrics &amp; Variance Decomposition", styles))
    story.append(
        _formula_box(
            [
                "MAE  = (1/m) * sum_i |y_i - y_hat_i|          RMSE = sqrt((1/m) * sum_i (y_i - y_hat_i)^2)",
                "R^2  = 1 - SSE / SST = 1 - sum_i (y_i - y_hat_i)^2 / sum_i (y_i - y_bar_test)^2",
                "ANOVA Decomposition:  SST (100%) = SS_between (91.2%) + SS_within (8.8%)",
            ],
            styles,
        )
    )
    story.append(
        _bullets(
            [
                "<b>Why RMSE >= MAE always:</b> Squaring errors gives extra weight to large misses; equality holds only if every error has identical magnitude.",
                "<b>Negative R² Explained:</b> Out-of-sample R² compares your error SSE against guessing the test mean (SST). Whenever SSE > SST (as in our unseen-province Spatial split: GB R² = -0.1719), R² becomes negative.",
                "<b>ANOVA Variance Split:</b> 91.2% of total yield variance lies <i>between provinces</i> (stable baseline differences), leaving 8.8% <i>within provinces</i> across years.",
            ],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 8
    # =========================================================================
    story.extend(_h2("Chapter 8 — Validation Theory, Spatio-Temporal Splits &amp; Nested CV", styles))
    story.append(
        Paragraph(
            "Standard random splits assume rows are <b>independent and identically distributed (i.i.d.)</b>. "
            "Panel climate-yield data violates i.i.d. due to temporal trends and spatial clustering within provinces. "
            "We therefore test three schemes in <font name='Courier'>src/splits.py</font>: <b>Stratified Random</b> "
            "(1 year per province held out), <b>Expanding-Window Temporal CV</b> (training strictly on past years "
            "to predict 2020, 2021, 2022, 2023), and <b>Stratified Spatial Split</b> (27 train / 7 unseen provinces "
            "&times; 3 seeds). To avoid tuning hyperparameters on the test set, <b>Nested 5-Fold GridSearchCV</b> "
            "splits only the training rows into 5 internal folds to pick optimal tree settings before scoring once on test.",
            styles["body"],
        )
    )

    # =========================================================================
    # CHAPTER 9
    # =========================================================================
    story.extend(_h2("Chapter 9 — Explainability: Impurity (MDI) vs. Permutation Importance", styles))
    story.append(
        _bullets(
            [
                "<b>Impurity Importance (MDI / Gini):</b> Sums weighted variance reduction across training splits. Fast, but computed on training data and biased toward correlated or high-cardinality features.",
                "<b>Permutation Importance (Primary, n_repeats=30 on Test Set):</b> Computes baseline test score s_0 = R²(y_test, f_hat(X_test)), randomly shuffles column <i>j</i> in X_test (breaking its link to y), and measures the drop <font name='Courier'>PI_j = s_0 - mean(s_{j,k})</font>. Passing the full Pipeline scores raw <font name='Courier'>Province</font> as a single feature.",
            ],
            styles,
        )
    )

    # =========================================================================
    # CHAPTER 10
    # =========================================================================
    story.extend(_h2("Chapter 10 — Uncertainty: Quantile Regression &amp; Prediction Intervals", styles))
    story.append(
        Paragraph(
            "A <b>Prediction Interval</b> [q_0.05(x), q_0.95(x)] aims to contain a single new observation 90% of the "
            "time. Instead of squared error, our two companion Gradient Boosting models minimize the asymmetric "
            "<b>Pinball (Quantile) Loss</b>:",
            styles["body"],
        )
    )
    story.append(
        _formula_box(
            [
                "L_alpha(y, y_hat) = max( alpha * (y - y_hat),  (alpha - 1) * (y - y_hat) )",
                "For alpha = 0.95: under-predicting (y > y_hat) costs 0.95 vs. 0.05 for over-predicting (19x!).",
                "For alpha = 0.05: over-predicting (y < y_hat) costs 0.95 vs. 0.05 for under-predicting.",
            ],
            styles,
        )
    )
    story.append(
        Paragraph(
            "Because the 5th, mean, and 95th models are trained independently, <font name='Courier'>app.py</font> "
            "guards against quantile crossing via <font name='Courier'>pi_low = min(q05, pred)</font> and "
            "<font name='Courier'>pi_high = max(q95, pred)</font>. Note that quantile intervals assume approximate "
            "exchangeability between training and test distributions.",
            styles["body"],
        )
    )

    # =========================================================================
    # CHAPTER 11
    # =========================================================================
    story.extend(_h2("Chapter 11 — Bonus Statistical Concepts From Our Audit", styles))
    story.append(
        _bullets(
            [
                "<b>Samuelson's Inequality (Why +/- 3 SD Cannot Fire on n=6):</b> For any sample of size <i>n</i> with sample mean and sample SD (ddof=1), the maximum possible |z-score| is strictly bounded by <font name='Courier'>(n - 1) / sqrt(n)</font>. For n = 6, <font name='Courier'>5 / sqrt(6) = 2.041</font>—making a 3-SD outlier threshold mathematically impossible to trigger per province.",
                "<b>Correlation vs. Causation (Confounding):</b> Geography/infrastructure acts as a confounder influencing both yield and regional climate (e.g., Java has both drier May–Oct seasons and dense irrigation). Isolating pure causal drought effects requires within-province fixed effects or longer district-level panels.",
            ],
            styles,
        )
    )

    doc.build(story, onFirstPage=_draw_chrome, onLaterPages=_draw_chrome)
    print(f"Generated {OUT_PDF}")


if __name__ == "__main__":
    build_pdf()
