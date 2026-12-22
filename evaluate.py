"""Delay model evaluation used in the report."""
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from shipping import features, folds, forest, load

x, y = features(), load()["late"]
for name, clf in [("Always late", DummyClassifier(strategy="most_frequent")),
                  ("Logistic regression", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))),
                  ("Random Forest", forest())]:
    p = cross_val_predict(clf, x, y, cv=folds(), method="predict_proba")[:, 1]
    pred = (p >= 0.5).astype(int)
    print(f"{name}|{accuracy_score(y, pred):.3f}|{precision_score(y, pred):.3f}|"
          f"{recall_score(y, pred):.3f}|{f1_score(y, pred):.3f}|{roc_auc_score(y, p):.3f}")
    if name == "Random Forest":
        print("confusion", confusion_matrix(y, pred).tolist())
        forest_fit = forest().fit(x, y)
        print(sorted(zip(forest_fit.feature_importances_.round(2).tolist(), x.columns), reverse=True)[:3])
