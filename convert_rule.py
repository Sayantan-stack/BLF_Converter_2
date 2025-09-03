import copy
import os
import pandas as pd
import sys
from copy import deepcopy
import csv
import math
import json
import tkinter as tk
from tkinter import messagebox
import numpy as np
import warnings

class ConvertRule:
    def show_warning(self, message):
        """Show a warning message box."""
        messagebox.showwarning("Warning", message)

    def __init__(self):

        self.blf_rules = dict()
        self.template_rules = dict()

        self.specifications_df = None
        self.rules_df = None

        # Target columns for inverting the values.
        self.target_columns = ['obs_vy', 'obs_posy', 'obs_objectYawAngle',
                               'lane0_distanceY', 'lane0_yawAngle', 'lane0_curvature', 'lane0_curvaturechange',
                               'lane1_distanceY', 'lane1_yawAngle', 'lane1_curvature', 'lane1_curvaturechange',
                               'lane2_distanceY', 'lane2_yawAngle', 'lane2_curvature', 'lane2_curvaturechange',
                               'lane3_distanceY', 'lane3_yawAngle', 'lane3_curvature', 'lane3_curvaturechange']

        # In Lane file below columns need to be checked for lost information.

        self.lane_csv_target_columns = ['lane0_beginX', 'lane0_endX', 'lane0_measureConfidence', 'lane0_distanceY',
                                        'lane0_yawAngle', 'lane0_curvature', 'lane0_curvaturechange', 'lane0_type',
                                        'lane1_beginX', 'lane1_endX', 'lane1_measureConfidence', 'lane1_distanceY',
                                        'lane1_yawAngle', 'lane1_curvature', 'lane1_curvaturechange', 'lane1_type',
                                        'lane2_beginX', 'lane2_endX', 'lane2_measureConfidence', 'lane2_distanceY',
                                        'lane2_yawAngle', 'lane2_curvature', 'lane2_curvaturechange', 'lane2_type',
                                        'lane3_beginX', 'lane3_endX', 'lane3_measureConfidence', 'lane3_distanceY',
                                        'lane3_yawAngle', 'lane3_curvature', 'lane3_curvaturechange', 'lane3_type']

        # Storing mark quality columns for setting the default value as 3.
        self.mark_quality_columns = ['lane0_mark_quality', 'lane1_mark_quality',
                                     'lane2_mark_quality', 'lane3_mark_quality']

        # Storing lane type columns for checking the instances when type is 2.
        self.lane_type_columns = ['lane0_type', 'lane1_type', 'lane2_type', 'lane3_type']
        self.lane_type_undecided_value = 2
        self.lane_type_dashed_value = 0

        self.mark_quality_default_value = 3

    def read_signal_info_from_excel_json(self, SettingScene_Path):
        """Read signal information from an Excel file or a JSON file."""
        json_path, xlsx_path = (os.path.join(SettingScene_Path, fname) for fname in
                                ["blf_extraction_rules.json", "blf_extraction_rules.xlsx"])

        # Check if files exists and read it
        if os.path.exists(json_path):
            self.read_json_data(json_path)
        elif os.path.exists(xlsx_path):
            self.read_excel_data(xlsx_path)
        else:
            self.show_warning("blf_extraction_rules file Not found.")


    def read_json_data(self, filepath):
        """Read data from a JSON file."""
        try:
            with open(filepath, 'r') as file:
                data = json.load(file)
            self.specifications_df = pd.DataFrame([list(data['specifications'][0].keys()), list(data['specifications'][0].values())])
            self.specifications_df.columns = self.specifications_df.iloc[0]
            self.specifications_df.drop(0, inplace=True)

            message_rules = data.get("Message_Rules", [])
            self.rules_df = pd.DataFrame(message_rules[0])

            # Suppress FutureWarnings
            warnings.filterwarnings("ignore", category=FutureWarning)

            # Replace "None" and empty strings with NaN added extra
            self.specifications_df.replace({"None": np.nan, "": np.nan}, inplace=True)
            self.rules_df.replace({"None": np.nan, "": np.nan}, inplace=True)

        except Exception as e:
            self.show_warning(f"Error reading JSON file: {e}")
            return

        #print("self.specifications_df json", self.specifications_df)
        #print("self.specifications_df.columns json", self.specifications_df.columns)
        #print("rules_df json", self.rules_df)

    def read_excel_data(self, filepath):
        """Read data from an Excel file."""
        try:
            self.specifications_df = pd.read_excel(filepath, sheet_name='Specifications', header=None)
            self.rules_df = pd.read_excel(filepath, sheet_name='Message_Rules', index_col=None)

            self.specifications_df = self.specifications_df.T
            self.specifications_df.columns = self.specifications_df.iloc[0]
            self.specifications_df.drop(0, inplace=True)

        except Exception as e:
            self.show_warning(f"Error reading Excel file: {e}")
            return

        #print("self.specifications_df excel", self.specifications_df)
        #print("self.specifications_df.columns excel", self.specifications_df.columns)
        #print("rules_df excel", self.rules_df)


    def show_warning(self, message):
        """Show a warning message box."""
        root = tk.Tk()
        root.withdraw()  # Hide the root window
        messagebox.showwarning("Warning", message)
        root.destroy()  # Destroy the root window after the messagebox is closed


    def read_rules(self, rules_path):

       # rules_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rules.xlsx')
        #current_dir = os.path.dirname(os.path.realpath(__file__))
        #rules_path =  os.path.join(setting_rules_path, "blf_extraction_rules.xlsx")
        #print("rules_path", rules_path)
       
        # Two Sheets: 1. Paths 2. Rules. Reading into separate variables.

        self.specifications_df = pd.read_excel(rules_path, sheet_name='Specifications', header=None)
        self.rules_df = pd.read_excel(rules_path, sheet_name='Message_Rules', index_col=None)

        self.specifications_df = self.specifications_df.T
        self.specifications_df.columns = self.specifications_df.iloc[0]
        self.specifications_df.drop(0, inplace=True)


    def check_rules(self):

        if self.blf_rules['Jump_Time'] is not None and type(self.blf_rules['Jump_Time']) not in [float, int]:
            #print('Jump time value format is invalid. Specify None if Jump time is not needed.')
            #print('If jump time is required, make sure that it is numeric.')

            sys.exit()

        if self.blf_rules['Jump_Frame'] is not None and type(self.blf_rules['Jump_Frame']) != int and not math.isnan(
                self.blf_rules['Jump_Frame']):
            #print('Jump frame value format is invalid. Specify None if Jump frame is not needed.')
            #print('If jump frame is required, make sure that it is integer.')

            sys.exit()

        if not self.validate_path(self.blf_rules['Template_Path']):
            #print('Error in input template path. Recheck the path or set None if not required.')
            sys.exit()

        if not self.validate_path(self.blf_rules['DBC_Path']):
            
            #print('Error in input DBC path. Recheck the path.')
            sys.exit()

        check_df = self.rules_df[self.rules_df.isna().any(axis=1)]

        if len(check_df) > 0:
            columns_check = check_df.columns[check_df.isna().any()].tolist()

            # Except Template_Name and OutputCSVName, other all columns should have some value.
            for column in columns_check:

                if column not in ['Template_Name', 'OutputCSVName']:
                    #print('Missing details in Rules. Kindly check again.')
                    #print('Missing details can result in errors.')

                    #print(check_df)

                    columns_check = check_df.columns[check_df.isna().any()].tolist()
                    #print('Columns with missing details are: ', columns_check)

                    sys.exit()

            output_type_val = check_df['Output_Type'].unique()

            for val in output_type_val:
                if val not in [0, 1]:
                    #print('Unexpected value in output type column, kindly check again.')
                    sys.exit()

    @staticmethod
    def validate_path(path):
        # If path is None or empty, return True.
        if path is None or (isinstance(path, float) and math.isnan(path)) or len(path) == 0:
            return True

        # Check if path exists.
        if os.path.exists(str(path)):
            return True
        else:
            return False

    @staticmethod
    def string_to_integer(parameter):

        # Parameter is an input defined in rules setting file. Due to behavior of Excel.
        # This input may get converted to string and result to unexpected error.
        # Below code will handle all exceptions and convert the string faithfully.

        try:
            # Check if input string is None or empty
            if parameter is None or len(parameter) == 0:
                return None

            # Attempt to convert the string to an integer
            num_parameter = float(parameter)
            return num_parameter
        except ValueError:
            # Handle the case where the input string is not an integer
            return None
        except TypeError:
            # Handle the case where the input is not a string
            return None

    def convert_rules(self):

        # Adding paths and key to rules dictionary.

        for column in self.specifications_df.columns:
            self.blf_rules[column] = self.specifications_df[column].iat[0]
            self.template_rules[column] = self.specifications_df[column].iat[0]

        if os.path.exists(str(self.blf_rules['Template_Path'])):
            #print('Below template files are found at the template path location: ')
            #print(os.listdir(self.blf_rules['Template_Path']))
            return []

        # Store unique messages and then store the values in dictionary.

        messages_list = self.rules_df['MessageName'].unique()

        for message in messages_list:
            self.blf_rules[message] = dict()

            message_rules = self.rules_df[self.rules_df['MessageName'] == message]

            self.blf_rules[message]['DBC_Name'] = message_rules['DBC_Name (.dbc)'].iat[0]

            # Storing the value as a string as the message ID is hexadecimal.
            self.blf_rules[message]['Message_ID'] = str(message_rules['MessageID (Hexadecimal)'].iat[0])
            self.blf_rules[message]['Signals'] = message_rules['SignalName'].tolist()

            # For FSViewer setting, below code will add rules for each object.
            # if int(message_rules['Output_Type'].iat[0]) == 1 and int(self.blf_rules['FSViewer_Setting']) == 1:
            #     multiplier = int(self.blf_rules['Type_1_Jump_Value'])
            #
            #     for i in range(2, 13):
            #
            #         If signal name format is changed from 'Objects_Signals_A', below code will require modifications.
            #
            #         message = message[:17] + str(i)
            #         message_id = int(str(message_rules['MessageID (Hexadecimal)'].iat[0]), 16) + multiplier*(i-1)
            #
            #         self.blf_rules[message] = dict()
            #
            #         self.blf_rules[message]['DBC_Name'] = message_rules['DBC_Name (.dbc)'].iat[0]
            #         self.blf_rules[message]['Message_ID'] = hex(message_id)
            #         self.blf_rules[message]['Signals'] = message_rules['SignalName'].tolist()
            #
            #         new_message_rules = copy.deepcopy(message_rules)
            #
            #         new_message_rules['MessageName'] = message
            #         new_message_rules['MessageID (Hexadecimal)'] = str(hex(message_id))[2:]
            #
            #         self.rules_df = pd.concat([self.rules_df, new_message_rules], ignore_index=True)
        templates_list = self.rules_df['Template_Name'].unique()

        for template in templates_list:

            if pd.isna(template):
                continue

            self.template_rules[template] = dict()

            template_rules = self.rules_df[self.rules_df['Template_Name'] == template]

            self.template_rules[template]['OutputCSVName'] = template_rules['OutputCSVName'].iat[0]

            self.template_rules[template]['Columns'] = template_rules['Col_Name'].tolist()
            self.template_rules[template]['Output_Type'] = template_rules['Output_Type'].tolist()

        #self.check_rules()

    @staticmethod
    def append_rows(array1, array2):
        result = []

        for row1, row2 in zip(array1, array2):
            new_row = row1 + row2
            result.append(new_row)

        return result

    @staticmethod
    def delete_rows_with_zero(array, header):
        # Find the index of the specified column header
        header_index = array[0].index(header) if header in array[0] else -1

        # Check if the header exists in the array
        if header_index == -1:
            return array

        # Filter rows based on the condition (value for the specified header is not 0)
        result = [row for row in array[1:] if row[header_index] != 0]

        # Include the header row in the result
        result = [array[0]] + result

        return result

    @staticmethod
    def rearrange_rows(array, csv_file_path):

        # Read the column sequence from the CSV file
        with open(csv_file_path, 'r') as csv_file:
            reader = csv.reader(csv_file)
            csv_columns = next(reader)

            #print('Template found for target csv: ', os.path.basename(csv_file_path))
            #print('Columns extracted from template csv are as below: ')
            #print(csv_columns)

        # Create a mapping of column indices in the original array
        # to their corresponding indices in the column sequence
        array_header = array[0]  # Assuming the first row of the array contains column names
        # array_column_mapping = {column: array_header.index(column) for column in array_header}
        csv_column_mapping = {column: csv_columns.index(column) for column in csv_columns}

        # Rearrange rows based on the column sequence and add 0 for missing columns
        result = [csv_columns]  # Include the header row

        for row in array[1:]:

            new_row = [0] * len(csv_columns)

            for i in range(0, len(row)):
                current_column = array_header[i]
                if current_column in csv_columns:
                    new_row[csv_column_mapping[current_column]] = row[i]

            # new_row = [row[array_column_mapping.get(column, None)] if column in array_header else 0 for column in
            #            csv_columns]

            result.append(new_row)

        # # Check for columns in CSV file not present in the input array
        # missing_columns = set(csv_columns) - set(array_header)
        # for column in missing_columns:
        #     index = csv_columns.index(column)
        #     for row in result[1:]:
        #         row.insert(index, str(0))

        return result

    def copy_value_from_next_row(self, target_csv):

        # This function will add value to intermediate rows containing no information for a particular lane.

        # Find indices of target columns
        header_row = target_csv[0]
        target_column_indices = [header_row.index(column) for column in self.lane_csv_target_columns
                                 if column in header_row]

        for i in range(1, len(target_csv) - 1):  # Iterate over rows except the first and last
            for index in target_column_indices:
                # Check if the current row has a zero value for the target column,
                # and both the before and after rows have non-zero values
                if target_csv[i][index] == 0 and target_csv[i - 1][index] != 0 and target_csv[i + 1][index] != 0:
                    # Copy the value from the next row to the current row
                    target_csv[i][index] = target_csv[i + 1][index]

        return target_csv

    def create_empty_fcan(self, output_list):

        fcan_template_csv_path = os.path.join(self.blf_rules['Template_Path'], 'FCANData.csv')

        if not os.path.exists(fcan_template_csv_path):
            #print('-----------------------------------')
            #print('FCANData.csv template file does not exist at the template path.')
            #print('FCANData.csv cannot be created.')
            return []

        # Read column headers from the format CSV file
        with open(fcan_template_csv_path, 'r', newline='') as csvfile:
            reader = csv.reader(csvfile)
            column_headers = next(reader)

        # Initialize the 2D array with column headers
        fcan_array = [column_headers]

        time_column_index = 0

        # Obtain the selected time column values
        time_values = [row[time_column_index] for row in output_list]

        # Find the position of the time column in the column headers
        target_time_column_position = column_headers.index('recieveTime')

        # Create rows for other columns with time values. Starting from 1 as at first position, there is column header.
        for time_value in time_values[1:]:
            row = [0] * len(column_headers)
            row[target_time_column_position] = time_value
            fcan_array.append(row)

        return fcan_array

    def invert_columns(self, target_csv):

        # Find the indices of target columns in the header row
        header_row = target_csv[0]
        target_column_indices = [header_row.index(column) for column in self.target_columns if column in header_row]

        # Multiply values in target columns by -1
        for row in target_csv[1:]:
            for index in target_column_indices:
                row[index] *= -1

        return target_csv

    def check_lane_type_values(self, target_csv):

        # Find the instances of lane type values = 2 and replace those with lane type = 1
        header_row = target_csv[0]
        target_column_indices = [header_row.index(column) for column in self.lane_type_columns if column in header_row]

        # Multiply values in target columns by -1
        for row in target_csv[1:]:
            for index in target_column_indices:
                if int(row[index]) == self.lane_type_undecided_value:
                    row[index] = self.lane_type_dashed_value
        return target_csv

    @staticmethod
    def convert_text_to_numeric(target_csv):
        for row in target_csv[1:]:
            for i, value in enumerate(row):
                try:
                    # Attempt to convert the value to a numeric type
                    numeric_value = round(float(value), 6)
                    # Check if the value is an integer, if so, convert it to int
                    if numeric_value.is_integer():
                        row[i] = float(numeric_value)
                    else:
                        row[i] = numeric_value
                except ValueError:
                    # If conversion fails, leave the value unchanged
                    pass
        return target_csv

    def set_mark_quality(self, target_csv):

        # This function will keep all the lane_mark_quality as 3.
        # Find the indices of target columns in the header row
        header_row = target_csv[0]
        target_column_indices = [header_row.index(column) for column in self.mark_quality_columns if
                                 column in header_row]

        # Storing value as 3 for each mark quality column.
        for row in target_csv[1:]:
            for index in target_column_indices:
                row[index] = self.mark_quality_default_value

        return target_csv

    def convert_output(self, output_val):

        # Creating dictionaries and lists to store the data.
        output_csvs = dict()

        utc_columns = []
        utc_timestamp_csv = []

        extra_columns = []
        extra_columns_data = []

        converted_csvs = dict()

        csv_dict = {
            'type_0_columns': ['time'],
            'type_1_columns': ['time'],
            'type_0': [],
            'type_1': []
        }

        input_columns = output_val[0]

        # input_column_rule = self.rules_df['SignalName'].tolist()
        input_column_rule = []

        signal_names = self.rules_df['SignalName'].tolist()
        message_names = self.rules_df['MessageName'].tolist()
        output_type = self.rules_df['Output_Type'].tolist()

        # For the case of similar signal names, adding message name to get unique name.
        for message_name, signal_name, signal_output_type in zip(message_names, signal_names, output_type):
            if signal_output_type == 0:
                input_column_rule.append(str(message_name) + '::' + str(signal_name))
            else:
                input_column_rule.append(str(signal_name))

        output_column_rule = self.rules_df['Col_Name'].tolist()
        output_csv_name = self.rules_df['OutputCSVName'].tolist()

        for data_row_index in range(1, len(output_val)):

            # Creating value lists with first value as time.
            type_0_val = [output_val[data_row_index][0]]
            type_1_val = [output_val[data_row_index][0]]

            # UTC value and extra value (Such as syncing IDs) lists.
            utc_val = []
            extra_val = []

            current_row_csv_dict = dict()

            for column_index in range(1, len(input_columns)):

                current_column = input_columns[column_index]

                current_column_output_type = None
                current_column_output_csv = None
                current_column_output_column = None

                for i in range(0, len(input_column_rule)):
                    # Getting the rules for each column.
                    if input_column_rule[i] in current_column:
                        current_column_output_type = output_type[i]
                        current_column_output_csv = output_csv_name[i]
                        current_column_output_column = output_column_rule[i]
                        break

                # If column is UTC, store it in UTC value list.
                if 'UTC' in current_column:

                    if 'UTC_Timestamp_Valid' in current_column:
                        current_column = 'UTC_Timestamp_Valid'

                    elif 'UTC_Timestamp' in current_column:
                        current_column = 'UTC_Timestamp'

                    elif 'CAN_UTC' in current_column:
                        current_column = 'CAN_UTC'

                    if current_column not in utc_columns:
                        utc_columns.append(current_column)

                    utc_val.append(output_val[data_row_index][column_index])
                    continue

                if current_column_output_column is None:
                    current_column_output_column = current_column

                # Extra columns such as sync object data will be stored in extra_val list.
                if current_column_output_type is None:
                    if current_column not in extra_columns:
                        extra_columns.append(current_column)
                    extra_val.append(output_val[data_row_index][column_index])
                    continue

                # If no output csv name is given, No_Set_Value will be used as placeholder.
                if current_column_output_csv in [None, '']:
                    current_column_output_csv = 'No_Set_Value'
                elif type(current_column_output_csv) in [int, float]:
                    if math.isnan(current_column_output_csv):
                        current_column_output_csv = 'No_Set_Value'

                if current_column_output_csv not in current_row_csv_dict.keys():
                    current_row_csv_dict[current_column_output_csv] = dict()
                    current_row_csv_dict[current_column_output_csv]['type_0_val'] = deepcopy(type_0_val)
                    current_row_csv_dict[current_column_output_csv]['type_1_val'] = deepcopy(type_1_val)

                if current_column_output_csv not in output_csvs.keys():
                    output_csvs[current_column_output_csv] = deepcopy(csv_dict)
                    if current_column_output_type:
                        output_csvs[current_column_output_csv]['type_1_columns'].append(current_column_output_column)
                    else:
                        output_csvs[current_column_output_csv]['type_0_columns'].append(current_column_output_column)

                # Based on output type, add values to each list.
                if current_column_output_type:
                    if current_column_output_column not in output_csvs[current_column_output_csv]['type_1_columns']:
                        output_csvs[current_column_output_csv]['type_1_columns'].append(current_column_output_column)

                    current_row_csv_dict[current_column_output_csv]['type_1_val'].append(
                        output_val[data_row_index][column_index])

                else:
                    if current_column_output_column not in output_csvs[current_column_output_csv]['type_0_columns']:
                        output_csvs[current_column_output_csv]['type_0_columns'].append(current_column_output_column)

                    current_row_csv_dict[current_column_output_csv]['type_0_val'].append(
                        output_val[data_row_index][column_index])

            for output_csv_key in current_row_csv_dict.keys():
                output_csvs[output_csv_key]['type_0'].append(
                    current_row_csv_dict[output_csv_key]['type_0_val'])
                output_csvs[output_csv_key]['type_1'].append(
                    current_row_csv_dict[output_csv_key]['type_1_val'])

            utc_timestamp_csv.append(utc_val)
            extra_columns_data.append(extra_val)

        # Converting the CSV data as per Output File requirement.
        for csv_key in output_csvs.keys():

            # Subtracting 1 as time is the first column in type_1_columns_list.
            type_1_columns_num = len(output_csvs[csv_key]['type_1_columns']) - 1

            # If there is no column with output type 1 simply save values with output type 0.
            if type_1_columns_num == 0:
                converted_csvs[csv_key] = [output_csvs[csv_key]['type_0_columns'] + utc_columns + extra_columns]
                output_csvs[csv_key]['type_0'] = self.append_rows(output_csvs[csv_key]['type_0'], utc_timestamp_csv)
                output_csvs[csv_key]['type_0'] = self.append_rows(output_csvs[csv_key]['type_0'], extra_columns_data)
                converted_csvs[csv_key].extend(output_csvs[csv_key]['type_0'])

                if 'Cocoon' in csv_key:
                    converted_csvs[csv_key][0][0] = 'elapsed_time'
                elif 'FCAN' in csv_key:
                    converted_csvs[csv_key][0][0] = 'recieveTime'

                if 'Cocoon' in csv_key or 'FCAN' in csv_key:

                    if self.blf_rules['Filter_Column'] is not None and type(self.blf_rules['Filter_Column']) == str:
                        # Deleting rows where obs_id is zero.
                        converted_csvs[csv_key] = self.delete_rows_with_zero(converted_csvs[csv_key],
                                                                             self.blf_rules['Filter_Column'])

                    if csv_key != 'No_Set_Value':
                        if csv_key not in os.listdir(self.blf_rules['Template_Path']):
                            #print('--------------------------------------------')
                            #print('Template not found for target csv: ', csv_key)
                            #print('Template files found at template path are as below: ')
                            #print(os.listdir(self.blf_rules['Template_Path']))
                            #print('--------------------------------------------')
                            return []

                    if csv_key in os.listdir(self.blf_rules['Template_Path']):
                        # If template is given then converting output CSV to match the template file.
                        csv_template_path = os.path.join(self.blf_rules['Template_Path'], csv_key)
                        converted_csvs[csv_key] = self.rearrange_rows(converted_csvs[csv_key], csv_template_path)

                    elif self.string_to_integer(str(self.blf_rules['Max_Lines'])) is not None:

                        max_lines = self.string_to_integer(str(self.blf_rules['Max_Lines']))

                        # -1 will be set as the numeric value to represent that all output values are needed.

                        if max_lines != -1:

                            if len(converted_csvs[csv_key]) > max_lines + 1:
                                converted_csvs[csv_key] = converted_csvs[csv_key][0:max_lines + 1]

                    converted_csvs[csv_key] = self.invert_columns(converted_csvs[csv_key])

                    if 'Lane' in csv_key:
                        converted_csvs[csv_key] = self.set_mark_quality(converted_csvs[csv_key])
                        converted_csvs[csv_key] = self.copy_value_from_next_row(converted_csvs[csv_key])
                        converted_csvs[csv_key] = self.check_lane_type_values(converted_csvs[csv_key])

                # Due to some operations it is possible that some numbers may get stored as text.
                # Below function will convert those values to numeric again.
                # Removing this below call currently as there can be issues with some values being stored as 0.
                # converted_csvs[csv_key] = self.convert_text_to_numeric(converted_csvs[csv_key])

                continue

            if len(output_csvs[csv_key]['type_1']) > 1:
                type_1_row_length = len(output_csvs[csv_key]['type_1'][1])
            else:
                type_1_row_length = 0

            # Storing UTC and extra columns in the output CSV.
            converted_csvs[csv_key] = [
                output_csvs[csv_key]['type_1_columns'] + output_csvs[csv_key]['type_0_columns'][
                                                         1:] + utc_columns + extra_columns]

            # Renaming time column.
            if 'Cocoon' in csv_key:
                converted_csvs[csv_key][0][0] = 'elapsed_time'
            elif 'FCAN' in csv_key:
                converted_csvs[csv_key][0][0] = 'recieveTime'

            converted_val_matrix = []
            current_val_0_index = 0

            # Adding UTC and extra columns data to type-0 data.
            output_csvs[csv_key]['type_0'] = self.append_rows(output_csvs[csv_key]['type_0'], utc_timestamp_csv)
            output_csvs[csv_key]['type_0'] = self.append_rows(output_csvs[csv_key]['type_0'], extra_columns_data)

            data_matrix_length = len(output_csvs[csv_key]['type_1'])

            # Iterating through each type-1 value and modifying each row by adding type-1 and type-0 values.
            for current_val_1_index in range(1, data_matrix_length):

                column_index = 1

                while column_index < type_1_row_length:
                    converted_row_vals = [output_csvs[csv_key]['type_1'][current_val_1_index][0]]

                    converted_row_vals.extend(output_csvs[csv_key]['type_1'][current_val_1_index][
                                              column_index:column_index + type_1_columns_num])

                    while current_val_0_index < data_matrix_length:
                        if output_csvs[csv_key]['type_0'][current_val_0_index][0] == converted_row_vals[0]:
                            converted_row_vals.extend(output_csvs[csv_key]['type_0'][current_val_0_index][1:])
                            break
                        current_val_0_index = current_val_0_index + 1

                    converted_val_matrix.append(converted_row_vals)
                    column_index = column_index + type_1_columns_num

            converted_csvs[csv_key].extend(converted_val_matrix)

            if self.blf_rules['Filter_Column'] is not None and type(self.blf_rules['Filter_Column']) == str:
                # Deleting rows where obs_id is zero.
                converted_csvs[csv_key] = self.delete_rows_with_zero(converted_csvs[csv_key],
                                                                     self.blf_rules['Filter_Column'])

            if csv_key != 'No_Set_Value':
                if csv_key not in os.listdir(self.blf_rules['Template_Path']):
                    #print('--------------------------------------------')
                    #print('Template not found for target csv: ', csv_key)
                    #print('Template files found at template path are as below: ')
                    #print(os.listdir(self.blf_rules['Template_Path']))
                    #print('--------------------------------------------')
                    return []

            if csv_key in os.listdir(self.blf_rules['Template_Path']):
                # If template is given then converting output CSV to match the template file.
                csv_template_path = os.path.join(self.blf_rules['Template_Path'], csv_key)
                converted_csvs[csv_key] = self.rearrange_rows(converted_csvs[csv_key], csv_template_path)

            elif self.string_to_integer(str(self.blf_rules['Max_Lines'])) is not None:

                max_lines = self.string_to_integer(str(self.blf_rules['Max_Lines']))

                # -1 will be set as the numeric value to represent that all output values are needed.

                if max_lines != -1:
                    if len(converted_csvs[csv_key]) > max_lines + 1:
                        converted_csvs[csv_key] = converted_csvs[csv_key][0:max_lines + 1]

            if 'Cocoon' in csv_key or 'FCAN' in csv_key:
                converted_csvs[csv_key] = self.invert_columns(converted_csvs[csv_key])

            if 'Lane' in csv_key:
                converted_csvs[csv_key] = self.set_mark_quality(converted_csvs[csv_key])
                converted_csvs[csv_key] = self.copy_value_from_next_row(converted_csvs[csv_key])
                converted_csvs[csv_key] = self.check_lane_type_values(converted_csvs[csv_key])

            # Due to some operations it is possible that some numbers may get stored as text.
            # Below function will convert those values to numeric again.
            # Removing this below call currently as there can be issues with some values being stored as 0.
            # converted_csvs[csv_key] = self.convert_text_to_numeric(converted_csvs[csv_key])

        return converted_csvs

    def main(self, setting_rules_path):

        #self.read_rules(setting_rules_path)
        self.read_signal_info_from_excel_json(setting_rules_path)
        self.convert_rules()
