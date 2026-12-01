import joblib
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import train_test_split

from config import FEATURE_COLUMNS, MODEL_PATH

RANDOM_STATE = 42


def main() -> None:
    iris = load_iris()
    X_train, X_test, y_train, y_test = train_test_split(
        iris.data, iris.target, test_size=0.2, random_state=RANDOM_STATE, stratify=iris.target
    )

    model = RandomForestClassifier(n_estimators=50, max_depth=3, random_state=RANDOM_STATE)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    print(f"Test accuracy: {accuracy_score(y_test, y_pred):.3f}")
    print(f"Test F1 (macro): {f1_score(y_test, y_pred, average='macro'):.3f}")

    joblib.dump(
        {
            "model": model,
            "feature_names": FEATURE_COLUMNS,
            "target_names": list(iris.target_names),
        },
        MODEL_PATH,
    )
    print(f"Model saved to {MODEL_PATH}")


if __name__ == "__main__":
    main()
