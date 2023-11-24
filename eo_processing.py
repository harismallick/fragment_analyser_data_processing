import pandas as pd
from datetime import datetime

def open_file():
    
    # with open("2023 06 13 12H 07M Peak Table_FA_automation.csv", 'r') as file:
    df = pd.read_csv("2023 06 13 12H 07M Peak Table_FA_automation.csv") 
    
    return df

def look_at_data(raw_df):
    letters = ["A", "B", "C", "D", "E", "F", "G", "H"]
    numbers = [1,2,3,4,5,6,7,8,9,10,11,12]
    well_array = []
    for letter in letters:
        for number in numbers:
            well_array.append(letter + str(number))

    # print(well_array)
    for well_id in well_array:
        if well_id in raw_df["Well"].values:
            custom_rows = raw_df.loc[raw_df['Well'] == well_id]
            # print(custom_rows, end="\n\n")
            yield custom_rows

def data_manipulation(filtered_data, polya_max, polya_min):
    # if condition to check for Size (bp) in range of polya_max and polya_min

    df_polya_range = filtered_data.loc[(filtered_data["Size (bp)"] >= polya_min) & (filtered_data["Size (bp)"] <= polya_max), ["Well", "Size (bp)", "ng/ul"]]

    concentration_sum = df_polya_range["ng/ul"].sum()
    relative_conc = []
    pa_truncation = []
    for row in df_polya_range.values:
        # print(row)
        relative_conc.append(round(row[2] / concentration_sum, 3))
        pa_truncation.append(polya_max - row[1])

    # print(concentration_sum)
    # print(relative_conc, pa_truncation)
    df_polya_range["fragment %"] = relative_conc
    df_polya_range["truncation (bp)"] = pa_truncation
    # print(df_polya_range)
    return df_polya_range

def output_to_csv(dataframe, date_time):

    dataframe.to_csv(f"{date_time}_output.csv", mode="a", index=False)

    return "file writing complete"

def main():
    polya_max = 290
    polya_length = 100
    polya_min = polya_max - polya_length

    timestamp = datetime.now()
    date_time = timestamp.strftime("%Y-%m-%d_%H-%M-%S")

    raw_df = open_file()
    # print(raw_df)
    filtered_df = look_at_data(raw_df)
    # print(filtered_df)
    for data in filtered_df:
        output_data = data_manipulation(data, polya_max, polya_min)
        print(output_data)
        output_to_csv(output_data, date_time)
    return 0

if __name__ == '__main__':
    main()