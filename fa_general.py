import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd
import re
import uuid
from zipfile import ZipFile

def open_file(path):
    
    df = pd.read_csv(path) 
    return df

def create_output_directory(uuid) -> None:
    os.mkdir(f"./output/{uuid}")
    return

def create_96_well():
    letters = ["A", "B", "C", "D", "E", "F", "G", "H"]
    numbers = [1,2,3,4,5,6,7,8,9,10,11,12]
    well_array = []
    for letter in letters:
        for number in numbers:
            well_array.append(letter + str(number))

    return well_array

def slice_fa_dataframe(raw_df):
    """Shrink the dataframe to only the necessary columns for data plotting. """
    df_sliced = raw_df.iloc[0:-1, 0:5]
    # df_sliced = pd.DataFrame(raw_df.iloc[0:-1, 0:5])
    return df_sliced

def data_for_bar_plot(well_array, dataframe):
    for well_id in well_array:
        if well_id in dataframe["Well"].values:
            get_sample_name = dataframe.loc[dataframe["Well"] == well_id, ["Sample ID"]]
            sample_name = get_sample_name.iloc[0].values[0]
            # print(sample_name)
            sample_data = dataframe.loc[dataframe["Well"] == well_id, ["Size (bp)", "% (Conc.) (ng/uL)"]]
            # print(sample_data)
            yield (sample_name, sample_data)

def plot_bar_chart(run_id, sample_tuple) -> None:
    name_elements = re.split("[/\s*\t\r\.-]", sample_tuple[0])
    name = "-".join(name_elements)
    # print(name)
    data = sample_tuple[1]
    data_for_plot = data.iloc[0:, 1].tolist()
    legend_list = data.iloc[0:, 0].tolist()
    remove_null_values(data_for_plot, legend_list) # Null cells can cause issues in data plotting; removing is ideal
    # print(len(data_for_plot))
    # print(len(legend_list))

    test = pd.DataFrame(data_for_plot, index=legend_list, columns=["Fragment analyser peaks"])

    test.plot(kind="bar")
    for i in range(len(legend_list)):
        plt.text(i, data_for_plot[i], data_for_plot[i], ha="center")

    plt.xlabel("Fragment Size (bp)")
    plt.ylabel("Relative %")
    plt.title(sample_tuple[0])
    ax = plt.gca()
    ax.set_ylim([0, 100])
    plt.savefig(f"./output/{run_id}/{name}.png", bbox_inches="tight")
    plt.close()
    return

def remove_null_values(data_array, legend_array):
    for data, legend in zip(data_array, legend_array):
        if np.isnan(data):
            # print("Nan found")
            data_array.remove(data)
            legend_array.remove(legend)
    return (data_array, legend_array)

def zip_data(uuid) -> None:
    files_array = os.listdir(f"./output/{uuid}")
    for file in files_array:
        with ZipFile(f"./output/{uuid}/{uuid}.zip", "a") as zip:
            zip.write(f"./output/{uuid}/{file}", arcname=file)
    return
def main():
    run_id = uuid.uuid4()
    create_output_directory(run_id)
    path = "./2023 11 14 16H 50M Peak Table.csv"
    raw_data = open_file(path)
    well_array = create_96_well()
    sliced_df = slice_fa_dataframe(raw_data)
    sample_iterator = data_for_bar_plot(well_array, sliced_df)
    for sample_tuple in sample_iterator:
        plot_bar_chart(run_id, sample_tuple)

    print(f"Data plotting complete for {run_id}")
    zip_data(run_id)
    print(f"File zipping complete for {run_id}")
    return

if __name__ == '__main__':
    main()