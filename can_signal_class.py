import math
import cantools
import can
import os


class Message:
    def __init__(self, dbc_name: str, dbc_can, address: int, page_name: str):
        self.dbc_name = dbc_name
        self.dbc_can = dbc_can
        self.address = address
        self.page_name = page_name
        self.signal_list = []
        self.data_list = []
        self.len_data_list = 0


"""
@brief Converter継承用クラス
""" 


class Converter:
    def __init__(self, key):
        self.message_list: list = []
        self.signal_name: list = []

        self.start_area = 100000
        self.end_area = 0
        self. stack_frame = 0
        self.key = key
        self.msg_list = []

        self.len_message_list = 0

    def init_set(self):
        # CSV出力信号列として出力文字列設定
        for i in range(len(self.message_list)):
            for j in range(len(self.message_list[i].signal_list)):
                self.signal_name.append(self.message_list[i].dbc_name + "::" + self.message_list[i].page_name + "::" +
                                        self.message_list[i].signal_list[j])
        # ID値の設定
        self.set_id_area()

    """
     @brief MessageID 取得必要メッセージについての最小値、最大値取得(処理効率用)
    """

    def set_id_area(self):
        self.start_area = 100000
        self.end_area = 0
        for i in range(len(self.message_list)):
            if self.message_list[i].address < self.start_area:
                self.start_area = self.message_list[i].address
            if self.end_area < self.message_list[i].address:
                self.end_area = self.message_list[i].address

    """
     @brief MessageIDが取得必要メッセージの範囲内かを判定する
    """

    def is_id_area(self, msg):
        if self.start_area <= msg.arbitration_id <= self.end_area:
            return True
        return False

    def stack_message(self, msg):
        # self.msg_listについて登場したメッセージについて一覧化
        if hex(msg.arbitration_id) in self.msg_list:
            pass
        else:
            self.msg_list.append(hex(msg.arbitration_id))

        if self.is_id_area(msg):
            # 抽出対象メッセージリストに入っているかを確認し、入っている場合にはメッセージ追加
            for i in range(len(self.message_list)):
                if (self.stack_frame != 0 and
                        self.stack_frame - 1 < len(self.message_list[i].data_list) and
                        self.message_list[i].address == msg.arbitration_id):
                    self.message_list[i].data_list[self.stack_frame - 1] = msg
    """
    @brief MessageIDが一致する場合、メッセージ分の配列追加
    """

    def incriment(self, msg):
        if msg.arbitration_id == self.key:
            for i in range(self.len_message_list):
                self.message_list[i].data_list.append(None)
            self.stack_frame += 1

    def ret_name(self):
        return self.signal_name

    def ret_time(self, target_frame):
        for i in range(self.len_message_list):
            if target_frame < self.message_list[i].len_data_list:
                if self.key == self.message_list[i].address and \
                        self.message_list[i].data_list[target_frame] is not None:
                    return self.message_list[i].data_list[target_frame].timestamp
            else:
                #print("key message is not detected.")
                break

        return 0

    """
     指定キーについての最大出現数を返す
    """

    def ret_max_frame(self):
        for i in range(self.len_message_list):
            if self.key == self.message_list[i].address:
                return self.message_list[i].len_data_list
        return 0

    def ret_output(self, target_frame):
        value = []
        for i in range(self.len_message_list):
            if (target_frame < self.message_list[i].len_data_list and
                    self.message_list[i].data_list[target_frame] is not None):
                Signals = self.message_list[i].dbc_can.get_message_by_name(self.message_list[i].page_name).decode(
                    self.message_list[i].data_list[target_frame].data, decode_choices=False)
                #print(self.message_list[i].data_list[target_frame])
                for j in range(len(self.message_list[i].signal_list)):
                    value.append(Signals[self.message_list[i].signal_list[j]])
            else:
                for j in range(len(self.message_list[i].signal_list)):
                    value.append(0)
        return value


class ME_Object_Set(Converter):
    def __init__(self, dbc_path, rule_reader):

        self.rule_reader = rule_reader

        key_message_id = self.rule_reader.blf_rules['Key_Message_ID']

        super(ME_Object_Set, self).__init__(int(str(key_message_id), 16))

        # self.dbc_str = "meObjects"
        # self.dbc_can = cantools.database.load_file(dbc_path + "//" + self.dbc_str + ".dbc")

        """
          1.DBC名メッセージIDや出力名称を登録
          2.出力
        """

        for signal_key in self.rule_reader.blf_rules.keys():

            if type(self.rule_reader.blf_rules[signal_key]) == dict:

                self.dbc_str = self.rule_reader.blf_rules[signal_key]['DBC_Name']
                self.dbc_can = cantools.database.load_file(
                    self.rule_reader.blf_rules['DBC_Path'] + os.path.sep + self.dbc_str + ".dbc")

                size = len(self.message_list)
                self.message_list.append(Message(self.rule_reader.blf_rules[signal_key]['DBC_Name'], self.dbc_can,
                                                 int(self.rule_reader.blf_rules[signal_key]['Message_ID'], 16),
                                                 signal_key))

                for signal in self.rule_reader.blf_rules[signal_key]['Signals']:
                    self.message_list[size].signal_list.append(signal)

        # size = len(self.message_list)
        # self.message_list.append(Message(self.dbc_str , self.dbc_can ,  int("4FF", 16) , "Objects_Header" ))
        # #self.message_list[size].signal_list.append("Sync_Frame_Index" )
        # #self.message_list[size].signal_list.append("Num_Of_Video_Objs")
        # #self.message_list[size].signal_list.append("OBJ_VD_CIPV_ID")
        # self.message_list[size].signal_list.append("OBJ_Is_Blocked_Left")
        # self.message_list[size].signal_list.append("OBJ_Is_Blocked_Right")
        # self.message_list[size].signal_list.append("OBJ_VD_Allow_Acc")

        # size = len(self.message_list)
        # self.message_list.append(Message(self.dbc_str , self.dbc_can ,  int("501", 16) , "Objects_Signals_A1" ))
        # self.message_list[size].signal_list.append("OBJ_ID_1")

        # size = len(self.message_list)
        # self.message_list.append(Message(self.dbc_str , self.dbc_can ,  int("503", 16) , "Objects_Signals_C1" ))
        # self.message_list[size].signal_list.append("OBJ_Long_Distance")
        # self.message_list[size].signal_list.append("OBJ_Lat_Distance")

        self.max_num = int(self.rule_reader.string_to_integer(str(self.rule_reader.blf_rules['Max_Sync_ID'])))

        if self.max_num is None or math.isnan(self.max_num):
            self.max_num = 0

        self.dbc_str = "meObjects"
        self.dbc_can = cantools.database.load_file(dbc_path + "//" + self.dbc_str + ".dbc")

        for i in range(self.max_num):
            target_num = i + 1

            size = len(self.message_list)
            self.message_list.append(Message(self.dbc_str, self.dbc_can,  1281 + i*5, "Objects_Signals_A" +
                                             str(target_num)))
            self.message_list[size].signal_list.append("OBJ_ID_1")
            # self.message_list[size].signal_list.append("OBJ_Object_Class")
            # self.message_list[size].signal_list.append("OBJ_Width")
            # self.message_list[size].signal_list.append("OBJ_Length")
            # self.message_list[size].signal_list.append("OBJ_Motion_Status")
            # self.message_list[size].signal_list.append("OBJ_Motion_Category" )
            # self.message_list[size].signal_list.append("OBJ_Motion_Orientation")

            # size = len(self.message_list)
            # self.message_list.append(Message(self.dbc_str , self.dbc_can , 1281 + (i*5)+1 ,
            #                           "Objects_Signals_B" + str(target_num) ))
            # self.message_list[size].signal_list.append("OBJ_Abs_Lat_Velocity" )
            # self.message_list[size].signal_list.append("OBJ_Abs_Long_Velocity" )
            # self.message_list[size].signal_list.append("Relative_Long_Velocity_" + str(target_num))
            # self.message_list[size].signal_list.append("Relative_Lat_Velocity_" + str(target_num))
            # self.message_list[size].signal_list.append("OBJ_Lane_Assignment_" + str(target_num))

            size = len(self.message_list)
            self.message_list.append(Message(self.dbc_str , self.dbc_can , 1281 + (i*5)+2 , "Objects_Signals_C" + str(target_num) ))
            self.message_list[size].signal_list.append("OBJ_Long_Distance")
            self.message_list[size].signal_list.append("OBJ_Lat_Distance")

            # size = len(self.message_list)
            # self.message_list.append(Message(self.dbc_str , self.dbc_can , 1281 + (i*5)+4, "Objects_Signals_E" + str(target_num) ))
            # self.message_list[size].signal_list.append("OBJ_Visibility_Side")

        # self.dbc_str = "meUTC_TS"
        # self.dbc_can = cantools.database.load_file(dbc_path + "//" + self.dbc_str + ".dbc")
        #
        # size = len(self.message_list)
        # self.message_list.append(Message(self.dbc_str, self.dbc_can, int("7EB", 16), "Sync_UTC_TS"))
        # self.message_list[size].signal_list.append("UTC_Timestamp")
        # self.message_list[size].signal_list.append("UTC_Timestamp_Valid")

        self.init_set()

        # 時間用特殊
        # self.signal_name.append("CAN_UTC")

        self.len_message_list = len(self.message_list)

    def ret_output(self, target_frame):
        value = super(ME_Object_Set, self).ret_output(target_frame)
        # 時間用特殊
        value.append(int(self.message_list[0].data_list[target_frame].timestamp * (10 ** 6)))
        return value


class Print_DBC:
    def __init__(self, target_dbc_file):
        self.message_list = []

        self.dbc_can = cantools.database.load_file(target_dbc_file)
        #print(self.dbc_can)
