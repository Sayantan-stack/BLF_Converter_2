import math
import os
import can
import sys
import pandas as pd
import argparse
import tkinter as tk
from tkinter import messagebox
# import cProfile
# import pstats

#sys.path.append((os.path.dirname(os.path.abspath(__file__)) + ('//lib//')).replace('/', os.sep))
import can_signal_class as My_Can
import csv_func as csv
import convert_rule


class BLFConverter:

    def __init__(self, rule_reader):
        self.rule_reader = rule_reader

        #print("read dbc")
        dbc_path = os.path.dirname(os.path.abspath(__file__)) + "//4.21.5"

        self.me_object_list = My_Can.ME_Object_Set(dbc_path, self.rule_reader)

        self.jump_time = self.me_object_list.rule_reader.string_to_integer(
                            str(self.me_object_list.rule_reader.blf_rules['Jump_Time']))
        self.jump_frame = int(self.me_object_list.rule_reader.string_to_integer(
                            str(self.me_object_list.rule_reader.blf_rules['Jump_Frame'])))

        self.check_jump_values()

    def check_jump_values(self):
        """
        Function to verify and update jump values if needed.
        """

        if self.jump_time is None and self.jump_frame is None:
            #print('Both jump time and jump frame values are set as invalid inputs.')
            #print('Recheck both values. At least one of the values should be integer.')
            sys.exit(-1)

        if self.jump_time is None:
            self.jump_frame = 1
        elif type(self.jump_time) in [int, float]:
            if math.isnan(self.jump_time):
                self.jump_time = 0

        if self.jump_frame is None:
            self.jump_frame = 1
        elif type(self.jump_frame) in [int, float]:
            if math.isnan(self.jump_frame):
                self.jump_frame = 1

    def get_message_data(self, blf_data):

        for msg in blf_data:
            try:
                self.me_object_list.incriment(msg)
                self.me_object_list.stack_message(msg)
            except:
                import traceback
                traceback.print_exc()

    def cvt_target_blf(self, blf_data):

        #print("read_message")
        # 時間については１列目に入力する
        output_list = [["Time"]]
        output_list[0].extend(self.me_object_list.ret_name())

        self.get_message_data(blf_data)

        for i in range(self.me_object_list.len_message_list):
            self.me_object_list.message_list[i].len_data_list = len(self.me_object_list.message_list[i].data_list)

        Timer = 0

        timestamp_before = self.me_object_list.ret_time(0)
        signal_max_frame = self.me_object_list.ret_max_frame()
        output_val_list = []

        if self.jump_time != 0:

            signal_max_time = self.me_object_list.ret_time(signal_max_frame - 1)

            frame = -1
            time = timestamp_before

            while time < signal_max_time:

                # Finding the correct frame as per jump time.
                while frame < signal_max_frame - 1:
                    frame = frame + 1
                    frame_time = self.me_object_list.ret_time(frame)
                    if time < frame_time:
                        break

                if frame > signal_max_frame - 1:
                    break

                try:
                    val_list = self.me_object_list.ret_output(frame)

                    current_frame_time = self.me_object_list.ret_time(frame)

                    Timer = Timer + (current_frame_time - timestamp_before)

                    size = len(output_val_list)
                    output_val_list.append([Timer])
                    output_val_list[size].extend(val_list)

                    timestamp_before = current_frame_time

                    time = time + self.jump_time

                except:
                    import traceback
                    traceback.print_exc()

        else:

            for frame in range(0, signal_max_frame, self.jump_frame):

                try:
                    if frame >= signal_max_frame:
                        break

                    val_list = self.me_object_list.ret_output(frame)

                    current_frame_time = self.me_object_list.ret_time(frame)

                    Timer = Timer + (current_frame_time - timestamp_before)

                    size = len(output_val_list)
                    output_val_list.append([Timer])
                    output_val_list[size].extend(val_list)

                    timestamp_before = current_frame_time

                except:
                    #print(frame)
                    import traceback
                    traceback.print_exc()

        #print("output")
        output_list.extend(output_val_list)

        return output_list

    def save_converted_output(self, output_list, output_dir, file_path):

        output_csvs = self.me_object_list.rule_reader.convert_output(output_list)

        folder_name = os.path.basename(file_path).split('.')[0]
        folder_path = os.path.join(output_dir, folder_name)
        dataframe = None
        for csv_key in output_csvs.keys():

            if csv_key != 'No_Set_Value':

                #if folder_name not in os.listdir(output_dir):
                #   os.mkdir(folder_path)

                if '.csv' not in csv_key:
                    csv_key = csv_key + '.csv'

                # csv.write_csv_file(os.path.join(folder_path, csv_key), output_csvs[csv_key])
                dataframe = pd.DataFrame(output_csvs[csv_key])

            else:
                # csv.write_csv_file(os.path.join(output_dir, os.path.basename(file_path) + '.csv'), output_csvs[csv_key])
                dataframe = pd.DataFrame(output_csvs[csv_key])
        # Convert DataFrame to CSV string
        csv_string = dataframe.to_csv(index=False , header = False)
        
        # Print CSV string with headers
        #print(f"Writing data to {file_path}:")
        print(csv_string)
        return csv_string

        # Checking if FCANData.csv is created. If not then create an empty file with only time information.
        # if os.path.exists(folder_path):
        #     if not os.path.exists(os.path.join(folder_path, 'FCANData.csv')):
        #         print('------------------------------')
        #         print('Creating an empty FCANData.csv')
        #         print('------------------------------')
        #         fcan_empty_array = self.me_object_list.rule_reader.create_empty_fcan(output_list)
        #         csv.write_csv_file(os.path.join(folder_path, 'FCANData.csv'), fcan_empty_array)


def cvt_target_csv(folder_path, output_dir, rule_reader):
    #print("read_csvs")

    output_list = [["Time"]]
    #print("read template")

    template_path = rule_reader.template_rules['Template_Path']

    #print("read_message")
    output_val_list = []

    for template in rule_reader.template_rules.keys():

        if type(rule_reader.template_rules[template]) != dict:
            continue

        csv_file = csv.get_csv(os.path.join(folder_path, template), True)
        output_list[0].extend(rule_reader.template_rules[template]['Columns'])

        jump_time = 0
        jump_frame = 0

        if rule_reader.template_rules['Jump_Frame'] is not None:
            jump_frame = rule_reader.template_rules['Jump_Frame']
        if rule_reader.template_rules['Jump_Time'] is not None:
            jump_time = rule_reader.template_rules['Jump_Time']

        timestamp_before = 0
        timer = 0
        signal_max_frame = len(csv_file.val_matrix)

        if csv_file.has_key('elapsed_time'):
            time_column = 'elapsed_time'

        else:
            time_column = 'recieveTime'

        signal_max_time = csv_file.get_val(signal_max_frame - 1, time_column)

        timestamp_before = csv_file.get_val(0, time_column)

        frame = -1
        time = 0

        if jump_time != 0:
            while time <= signal_max_time:

                # If jump time is given, finding the correct frame as per time.
                while frame < signal_max_frame - 1:

                    frame = frame + 1
                    frame_time = csv_file.get_val(frame, time_column)
                    if time < frame_time:
                        break

                try:
                    target_columns = rule_reader.template_rules[template]['Columns']

                    if rule_reader.template_rules[template]['Output_Type'] == 0:

                        val_list = []

                        for column in target_columns:
                            if csv_file.has_key(column):
                                val_list.append(csv_file.get_val(frame, column))
                            else:
                                #print(str(column) + ' is not found in key list for FSViewer file.')
                                #print('Kindly check the column name again.')
                                sys.exit(-1)

                        timer = timer + csv_file.get_val(frame, time_column) - timestamp_before

                        size = len(output_val_list)
                        # If timer value already exists then append to it. Otherwise add a new row.
                        if frame < size:
                            for i in range(size):
                                if timer >= output_val_list[i][0]:
                                    output_val_list[i].extend(val_list)
                                    break
                        else:
                            output_val_list.append([timer])
                            output_val_list[size].extend(val_list)

                        timestamp_before = csv_file.get_val(frame, time_column)

                    else:

                        val_matrix = []

                        current_frame_time = csv_file.get_val(frame, time_column)
                        check_frame_time = current_frame_time

                        timer = timer + csv_file.get_val(frame, time_column) - timestamp_before

                        # Read data of all frames with same time as check_frame_time
                        while current_frame_time == check_frame_time:
                            val_matrix.append([])
                            for column in target_columns:
                                if csv_file.has_key(column):
                                    val_matrix[-1].append(csv_file.get_val(frame, column))
                                else:
                                    #print(str(column) + ' is not found in key list for FSViewer file.')
                                    #print('Kindly check the column name again.')
                                    sys.exit(-1)
                            frame = frame + 1

                            if frame >= len(csv_file.val_matrix):
                                frame = frame - 1
                                break

                            current_frame_time = csv_file.get_val(frame, time_column)

                        size = len(output_val_list)
                        if frame < size:
                            for i in range(size):
                                if timer >= output_val_list[i][0]:
                                    for j in range(len(val_matrix)):
                                        output_val_list[i + j].extend(val_matrix[j])

                                    break
                        else:
                            for i in range(len(val_matrix)):
                                output_val_list.append([timer])
                                output_val_list[size + i].extend(val_matrix[i])

                        timestamp_before = csv_file.get_val(frame, time_column)

                except:

                    import traceback
                    traceback.print_exc()
                    sys.exit()

                time = time + jump_time

        else:
            # If jump frame is given, all other steps are same, except finding the next frame is not required.
            for frame in range(0, signal_max_frame, jump_frame):
                try:

                    target_columns = rule_reader.template_rules[template]['Columns']

                    if rule_reader.template_rules[template]['Output_Type'] == 0:

                        val_list = []
                        for column in target_columns:
                            if csv_file.has_key(column):
                                val_list.append(csv_file.get_val(frame, column))
                            else:
                                #print(str(column) + ' is not found in key list for FSViewer file.')
                                #print('Kindly check the column name again.')
                                sys.exit(-1)

                        timer = timer + csv_file.get_val(frame, time_column) - timestamp_before

                        size = len(output_val_list)
                        if frame < size:
                            for i in range(size):
                                if timer >= output_val_list[i][0]:
                                    output_val_list[i].extend(val_list)
                                    break
                        else:
                            output_val_list.append([timer])
                            output_val_list[size].extend(val_list)

                        timestamp_before = csv_file.get_val(frame, time_column)

                    else:

                        val_matrix = []

                        current_frame_time = csv_file.get_val(frame, time_column)
                        check_frame_time = current_frame_time

                        timer = timer + csv_file.get_val(frame, time_column) - timestamp_before

                        while check_frame_time == current_frame_time:
                            val_matrix.append([])
                            for column in target_columns:
                                if csv_file.has_key(column):
                                    val_matrix.append(csv_file.get_val(frame, column))
                                else:
                                    #print(str(column) + ' is not found in key list for FSViewer file.')
                                    #print('Kindly check the column name again.')
                                    sys.exit(-1)
                            frame = frame + 1

                            if frame >= len(csv_file.val_matrix):
                                frame = frame - 1
                                break

                            current_frame_time = csv_file.get_val(frame, time_column)

                        size = len(output_val_list)
                        if frame < size:
                            for i in range(size):
                                if timer >= output_val_list[i][0]:
                                    for j in range(len(val_matrix)):
                                        output_val_list[i + j].extend(val_matrix[j])

                                    break
                        else:
                            for i in range(len(val_matrix)):
                                output_val_list.append([timer])
                                output_val_list[size + i].extend(val_matrix[i])

                        timestamp_before = csv_file.get_val(frame, time_column)

                except:
                    import traceback
                    traceback.print_exc()
                    sys.exit()
    #print("output")
    output_list.extend(output_val_list)
    csv.write_csv_file(output_dir + "//" + os.path.basename(folder_path) + ".csv", output_list)


def main(blf_file_Path, setting_rules_path):
    # 子フォルダ全ファイルを検索
    dir_path = os.path.dirname(blf_file_Path)
    output_dir = dir_path
    if os.path.isdir(dir_path):
        # 対象ディレクトリの子ファイル検索
        # file_list = csv.get_child_file_list(dir_path, ".blf")
        file_list = blf_file_Path
        rule_reader = convert_rule.ConvertRule()
        rule_reader.main(setting_rules_path)
        converter = BLFConverter(rule_reader)

        blf_data = can.io.blf.BLFReader(blf_file_Path)
        output_data = converter.cvt_target_blf(blf_data)
        converter.save_converted_output(output_data, output_dir, file_list)

        # # If input directory is BLF files.
        # for i in range(len(file_list)):
        #     # profiler = cProfile.Profile()
        #     # profiler.enable()
        #     if "csv" not in os.path.basename(file_list[i]):
        #         #print(file_list[i])
        #         #print("read_blf")
        #         blf_data = can.io.blf.BLFReader(os.path.join(dir_path, file_list[i]))
        #         output_data = converter.cvt_target_blf(blf_data)
        #         converter.save_converted_output(output_data, output_dir, file_list[i])
        #     # profiler.disable()
        #     # stats = pstats.Stats(profiler)
        #     # stats.sort_stats('cumtime')
        #
        #     # Print the profiling results
        #     # stats.print_stats()
        #     return

        # If input directory is FSViewer's files.
        for fsv_folder in os.listdir(dir_path):

            fsv_folder_path = os.path.join(dir_path, fsv_folder)

            if os.path.isdir(fsv_folder_path):
                #print(fsv_folder)
                cvt_target_csv(fsv_folder_path, output_dir, rule_reader)


def show_warning():
    root = tk.Tk()
    root.withdraw()  # Hide the root window
    messagebox.showwarning("Warning", "Arguments were not added. Please provide the required paths.")
    root.destroy()

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Process blf log data signals.')
    parser.add_argument("blf_file_Path", nargs='?', help="BLF File Path")
    parser.add_argument("SettingScene_Directory_Path", nargs='?', help="Setting Scene Directory Path")
    args = parser.parse_args()

    if not args.blf_file_Path or not args.SettingScene_Directory_Path:
        show_warning()
    else:
        main(args.blf_file_Path, args.SettingScene_Directory_Path)