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

def split_train_test(df, train_ratio=0.8):
    train_df = df[:int(train_ratio*len(df))]
    test_df = df[int(train_ratio*len(df)):]
    return train_df, test_df

def k_fold_split(df, k=1, total_splits=10):
    start = (k-1)*len(df)//total_splits
    end = k*len(df)//total_splits
    validation_df = df[start:end]
    train_df = pd.concat([df[:start],df[end:]])
    return train_df, validation_df
 
def train_classifier(df):
    #p(x_i|"republican"),p(x_i|"democrat")
    classifier = {}
    classifier["republican"] = {}
    classifier["democrat"] = {}
    for j in range(1,df.shape[1]):
        classifier["republican"][j] = {}
        classifier["democrat"][j] = {}
    for i in range(df.shape[0]):
        for j in range(1,df.shape[1]):
            party = df.iloc[i,0]
            if df.iloc[i,j] in classifier[party][j]:
                classifier[party][j][df.iloc[i,j]] += 1
            else:
                classifier[party][j][df.iloc[i,j]] = 1
    return classifier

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

    df_train, df_test = split_train_test(df)
    for k in range(1, 11):
        df_train, df_val = k_fold_split(df_train, k)
        train_threefold_classifier(df_train)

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