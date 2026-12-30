import pandas as pd
import numpy as np

def read_data():
    return pd.read_csv(
        "house-votes-84.data",
        header=None,
        na_values="?",
    )

def split_train_test(df, train_ratio=0.8):
    train_df = df[:int(train_ratio*len(df))]
    test_df = df[int(train_ratio*len(df)):]
    return train_df, test_df

def split_data(df):
    df = df.sample(frac=1, random_state=42)
    republicans = df.loc[df[0] == 'republican']
    democrats = df.loc[df[0] == 'democrat']

    train_republicans, test_republicans = split_train_test(republicans)
    train_democrats, test_democrats = split_train_test(democrats)
    return pd.concat([train_republicans, train_democrats]), pd.concat([test_republicans, test_democrats]) 

def k_fold_split(df, k=1, total_splits=10):
    start = (k-1)*len(df)//total_splits
    end = k*len(df)//total_splits
    validation_df = df[start:end]
    train_df = pd.concat([df[:start],df[end:]])
    return train_df, validation_df
 
def train_classifier(df, classes, alpha=1):
    #p(x_i|"republican"),p(x_i|"democrat")
    def build_default_classifier(classes):
        classifier = {}
        for party in ["republican", "democrat"]:
            classifier[party] = {}
            for j in range(1,df.shape[1]):
                if classes == 2:
                    classifier[party][j] = {
                        "y": 0,
                        "n": 0,
                    }
                elif classes == 3:
                    classifier[party][j] = {
                        "y": 0,
                        "n": 0,
                        "u": 0,
                    }
                else:
                    raise Exception("incorrect number of classes")
        return classifier
    
    classifier = build_default_classifier(classes)
    for i in range(df.shape[0]):
        for j in range(1,df.shape[1]):
            party = df.iloc[i,0]
            classifier[party][j][df.iloc[i,j]] += 1
    party_count = {}
    for party in ["republican", "democrat"]:
        party_count[party] = (df[0] == party).sum()
        for j in range(1, df.shape[1]):
            for c in list(classifier[party][j].keys()):
                classifier[party][j][c] = (classifier[party][j][c]+alpha)/(party_count[party]+alpha*classes)
    
    for party in ["republican", "democrat"]:
        party_count[party] /= df.shape[0]
    
    return classifier, party_count

def infer_classifier(data, classifier, party_priors):
    def get_log_probability_for_class(data, classifier, party_priors, party):
        total_log_prob = np.log(party_priors[party])
        for j in range(1,len(data)):
            total_log_prob += np.log(classifier[party][j][data[j]])
        return total_log_prob
    republican_probability = get_log_probability_for_class(data, classifier, party_priors, "republican") 
    democrat_probability = get_log_probability_for_class(data, classifier, party_priors, "democrat")
    if republican_probability >= democrat_probability:
        return "republican"
    else:
        return "democrat"

def eval_classifier(classifier, party_priors, eval_df, dataset_name="validation"):
    correct = 0
    for i in range(eval_df.shape[0]):
        prediction = infer_classifier(eval_df.iloc[i], classifier, party_priors)
        if prediction == eval_df.iloc[i,0]:
            correct += 1 
    print(f"Accuracy for {dataset_name} dataset: ", correct/eval_df.shape[0])
    return correct/eval_df.shape[0]
    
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
    df_train, df_test = split_data(df)
    
    best_classifier = {}
    best_accuracy = 0
    for k in range(1, 11):
        df_train, df_val = k_fold_split(df_train, k)
        classifier, party_priors = train_classifier(df_train, 3)
        accuracy = eval_classifier(classifier, party_priors, df_val)
        if accuracy > best_accuracy:
            best_classifier = classifier
    eval_classifier(best_classifier, party_priors, df_test, "test")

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
    df_train, df_test = split_data(df)

    best_classifier = {}
    best_accuracy = 0
    for k in range(1, 11):
        df_fold_train, df_val = k_fold_split(df_train, k)
        classifier, party_priors = train_classifier(df_fold_train, 3)
        accuracy = eval_classifier(classifier, party_priors, df_val)
        if accuracy > best_accuracy:
            best_classifier = classifier
    eval_classifier(best_classifier, party_priors, df_test, "test")

if __name__ == "__main__":
    mode = int(input())
    if mode == 0:
        threefold_solution()
    else:
        twofold_solution()