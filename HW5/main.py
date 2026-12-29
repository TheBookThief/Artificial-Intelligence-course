import pandas as pd
import numpy as np

def read_data():
    return pd.read_csv(
        "house-votes-84.data",
        header=None,
        na_values="?",
    )

def threefold_solution():
    df = read_data()
    def threefold_fill_empty(df):
        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                if pd.isna(df.iloc[i,j]):
                    df.iloc[i,j] = "u"
        return df
    df = threefold_fill_empty(df)

def twofold_solution():
    df = read_data()    
    def twofold_fill_empty(df):
        for j in range(df.shape[1]):
            entries = {}
            for i in range(df.shape[0]):
                if pd.notna(df.iloc[i,j]):
                    if df.iloc[i,j] in list(entries.keys()):
                        entries[df.iloc[i,j]] += 1
                    else:
                        entries[df.iloc[i,j]] = 1
            total = sum(list(entries.values()))
            for i in range(df.shape[0]):
                if pd.isna(df.iloc[i,j]):
                    outcome = np.random.binomial(1, list(entries.values())[0]/total)
                    if outcome == 1:
                        df.iloc[i,j] = list(entries.keys())[0]
                    else:
                        df.iloc[i,j] = list(entries.keys())[1]
        return df
    df = twofold_fill_empty(df)

if __name__ == "__main__":
    mode = int(input())
    if mode == 0:
        threefold_solution()
    else:
        twofold_solution()