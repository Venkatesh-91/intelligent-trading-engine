
import os
import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    confusion_matrix
)

from sklearn.dummy import DummyClassifier

from backend.app.models.dataset_preparation import (
    TradingDatasetBuilder
)


class TradingModelTrainer:

    def __init__(
        self,
        symbol="BTC-USD",
        test_size=0.2,
        random_state=42
    ):

        self.symbol = symbol
        self.test_size = test_size
        self.random_state = random_state

        self.model = RandomForestClassifier(
            n_estimators=300,
            max_depth=8,
            min_samples_split=15,
            min_samples_leaf=8,
            max_features="sqrt",
            class_weight="balanced",
            random_state=random_state,
            n_jobs=-1
        )

        self.feature_columns = None
        self.metrics = {}

        self.model_directory = "backend/saved_models"

        os.makedirs(
            self.model_directory,
            exist_ok=True
        )

    # 1. Prepare dataset
    def prepare_data(self):

        builder = TradingDatasetBuilder(
            symbol=self.symbol,
            prediction_horizon=1
        )

        dataset = builder.prepare_dataset()

        X, y = builder.get_features_and_target()

        self.feature_columns = X.columns.tolist()

        return X, y, dataset

    # 2. Chronological train-test split
    def split_data(self, X, y):

        split_index = int(
            len(X) * (1 - self.test_size)
        )

        X_train = X.iloc[:split_index]
        X_test = X.iloc[split_index:]

        y_train = y.iloc[:split_index]
        y_test = y.iloc[split_index:]

        print("\nDataset Split")
        print("-------------------------")
        print(f"Training records: {len(X_train)}")
        print(f"Testing records: {len(X_test)}")

        return X_train, X_test, y_train, y_test

    # 3. Baseline comparison
    def evaluate_baseline(self, X_train, X_test, y_train, y_test):

        baseline = DummyClassifier(
            strategy="most_frequent"
        )

        baseline.fit(X_train, y_train)

        predictions = baseline.predict(X_test)

        baseline_accuracy = accuracy_score(
            y_test,
            predictions
        )

        print("\nBaseline Model")
        print("-------------------------")
        print(
            f"Baseline Accuracy: {baseline_accuracy:.4f}"
        )

        return baseline_accuracy

    # 4. Train model
    def train_model(self, X_train, y_train):

        print("\nTraining Random Forest model...")

        self.model.fit(
            X_train,
            y_train
        )

        print("Model training completed.")

    # 5. Evaluate model
    def evaluate_model(self, X_test, y_test):

        predictions = self.model.predict(X_test)

        probabilities = self.model.predict_proba(X_test)

        upward_probability = probabilities[:, 1]

        self.metrics = {
            "accuracy": accuracy_score(
                y_test, predictions
            ),

            "precision": precision_score(
                y_test,
                predictions,
                zero_division=0
            ),

            "recall": recall_score(
                y_test,
                predictions,
                zero_division=0
            ),

            "f1_score": f1_score(
                y_test,
                predictions,
                zero_division=0
            ),

            "roc_auc": roc_auc_score(
                y_test,
                upward_probability
            )
        }

        print("\nModel Evaluation")
        print("-------------------------")

        for metric, value in self.metrics.items():

            print(
                f"{metric}: {value:.4f}"
            )

        print("\nClassification Report:")

        print(
            classification_report(
                y_test,
                predictions,
                zero_division=0
            )
        )

        print("\nConfusion Matrix:")

        print(
            confusion_matrix(
                y_test,
                predictions
            )
        )

        return predictions, probabilities

    # 6. Analyze feature importance
    def analyze_feature_importance(self):

        importance = pd.DataFrame({
            "Feature": self.feature_columns,
            "Importance": self.model.feature_importances_
        })

        importance = importance.sort_values(
            by="Importance",
            ascending=False
        )

        print("\nFeature Importance")
        print("-------------------------")

        print(
            importance.to_string(index=False)
        )

        return importance

    # 7. Generate probability-based prediction
    def generate_prediction(self, X):

        probabilities = self.model.predict_proba(X)

        results = pd.DataFrame({
            "Downward_Probability": probabilities[:, 0],
            "Upward_Probability": probabilities[:, 1]
        })

        results["Prediction"] = (
            results["Upward_Probability"] >= 0.5
        ).astype(int)

        results["Signal"] = results["Prediction"].map({
            0: "DOWN",
            1: "UP"
        })

        return results

    # 8. Save trained model
    def save_model(self):

        model_path = os.path.join(
            self.model_directory,
            f"{self.symbol.replace('-', '_')}_random_forest.joblib"
        )

        model_artifact = {
            "model": self.model,
            "feature_columns": self.feature_columns,
            "metrics": self.metrics
        }

        joblib.dump(
            model_artifact,
            model_path
        )

        print(
            f"\nModel saved successfully: {model_path}"
        )

    # 9. Execute complete training pipeline
    def run_training_pipeline(self):

        X, y, dataset = self.prepare_data()

        X_train, X_test, y_train, y_test = (
            self.split_data(X, y)
        )

        self.evaluate_baseline(
            X_train,
            X_test,
            y_train,
            y_test
        )

        self.train_model(
            X_train,
            y_train
        )

        self.evaluate_model(
            X_test,
            y_test
        )

        self.analyze_feature_importance()

        latest_prediction = self.generate_prediction(
            X_test.tail(5)
        )

        print("\nLatest Test Predictions")
        print("-------------------------")

        print(latest_prediction.to_string(index=False))

        self.save_model()

        return self.model, self.metrics


if __name__ == "__main__":

    trainer = TradingModelTrainer(
        symbol="BTC-USD",
        test_size=0.2
    )

    trainer.run_training_pipeline()
