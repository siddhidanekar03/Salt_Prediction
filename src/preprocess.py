# src/preprocess.py

import pandas as pd
from sklearn.model_selection import train_test_split

def load_and_preprocess_data(path):
    df = pd.read_csv(path)

    train, test = train_test_split(
        df,
        test_size=0.2,
        random_state=42
    )

    X_train = train.drop(columns=['date', 'salt_production'])
    y_train = train['salt_production']

    X_test = test.drop(columns=['date', 'salt_production'])
    y_test = test['salt_production']

    # Encode region
    X_train = pd.get_dummies(X_train, columns=['region'], drop_first=True)
    X_test = pd.get_dummies(X_test, columns=['region'], drop_first=True)

    # Align columns
    X_train, X_test = X_train.align(
        X_test,
        join='left',
        axis=1,
        fill_value=0
    )

    return X_train, X_test, y_train, y_test
