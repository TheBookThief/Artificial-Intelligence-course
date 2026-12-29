import pandas as pd
import numpy as np

def read_data():
    return pd.read_csv(
        "house-votes-84.data",
        header=None,
        na_values="?",
    )

def split_data(df):
    df = df.sample(frac=1, random_state=42)
    republicans = df.loc[df[0] == 'republican']
    democrats = df.loc[df[0] == 'democrat']
    return republicans, democrats
    
def k_fold_split(df, k=1):
    total_splits = 10
    republicans, democrats = split_data(df)

    def train_test_split(df, k):
        start = (k-1)*len(df)//total_splits
        end = k*len(df)//total_splits
        test_df = df[start:end]
        train_df = pd.concat([df[:start],df[end:]])
        return train_df, test_df

    train_republicans, test_republicans = train_test_split(republicans,k)
    train_democrats, test_democrats = train_test_split(democrats,k)
    return pd.concat([train_republicans,train_democrats]), pd.concat([test_republicans,test_democrats])
 
def threefold_solution():
    df = read_data()
    print(df)
    def threefold_fill_empty(df):
        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                if pd.isna(df.iloc[i,j]):
                    df.iloc[i,j] = "u"
        return df
    df = threefold_fill_empty(df)
    print(k_fold_split(df,1))

def twofold_solution():
    df = read_data()    
    print(df)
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