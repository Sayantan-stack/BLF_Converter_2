#!/usr/bin/python
#import re
import csv
import os
from datetime import datetime

"""
os.walkによって、dirが存在しない場合のrootフォルダを返す
"""
def get_child_file_list(target_dir_path , key):
    ret_list = []
    for root, dirs, files in os.walk(target_dir_path):
        for j in range(len(files)):
            if(key in files[j]):
                ret_list.append(root +"//"+ files[j])
    return ret_list

"""
スクリプト全容
vbox用ファイルを読みこみ(走行自車座標の読み込み)
Key_Val＿Listクラスで内容を返す
"""

class Key_Val_List:
    """
    コンストラクタ　原点座標が存在する場合は指定
    """    
    def __init__(self , key_list:list , val_matrix):  
        self.key_list = key_list      #key_list
        self.val_matrix = val_matrix #行列値        
        
    #対象キーを探索して削除する。Check_None後の処理を推奨
    def check_over_value(self , target_key , threshold , max_speed_threshold , count_threshold = 3):
        #ME_EGO Ref Long Dist
        target_col = -1
        for i in range(len(self.key_list)):
            if(self.key_list[i] == target_key):
                target_col = i
                break

        if(target_col != -1):
            swap_matrix = []

            #Threshold以上が、N回生じている区間を探索   
            start_col = 0
            count = 0                        
            for i in range( len(self.val_matrix) ):
                if(self.val_matrix[i][target_col] != None and self.val_matrix[i][target_col] > threshold):
                    count += 1
                    if( count_threshold < count):
                        start_col = i
                        break
                else:
                    count = 0
                    
            count = 0            
            end_col =  len(self.val_matrix)
            for i in range(start_col + 1 , len(self.val_matrix) ):
                if(self.val_matrix[i][target_col] != None and self.val_matrix[i][target_col] < threshold):
                    count += 1
                    if( count_threshold < count):
                        end_col = i
                        break
                else:
                    count = 0
                    
                    
            for i in range( start_col , end_col ):
                if(self.val_matrix[i][target_col] != None and self.val_matrix[i][target_col] < max_speed_threshold):
                    swap_matrix.append(self.val_matrix[i])
                    
            self.val_matrix = swap_matrix        
                     
        else:        
            print("could not get key   " + target_key)
            exit(-1)

    """
    get_val
    指定行番号と、指定列キーを入力してその値を返す
    """
    def get_val( self , row_num , col_str_key):
        for i in range(len(self.key_list)):            
            if(self.key_list[i] == col_str_key):
                return self.val_matrix[row_num][i]
                
        #print(self.key_list)
        print("could not get key " + col_str_key)
        exit(-1)
        return None


    """
    指定行番号と、指定列キーを入力してその値を返す
    """
    def has_key( self , col_str_key):
        for i in range(len(self.key_list)):            
            if(self.key_list[i] == col_str_key):
                return True
                
        return False
    
    
    #特定列の抽出
    def get_key(self, cut_key_list):

        cut_list_num = []
        for i in range(len( cut_key_list  )):
            find = False
            for j in range(len(self.key_list)):
                if(self.key_list[j] == cut_key_list[i]):
                    cut_list_num.append(j)
                    find = True
                    break
                    
            if(find == False):
                 #print(self.key_list)
                 print("could not key about "  + cut_key_list[i] )
                 exit(-1)

        
        matrix = []
        for i in range(len(self.val_matrix)):
            matrix.append([])
            for j in range(len(cut_list_num)):
                matrix[len(matrix) -1 ].append( self.val_matrix[i][cut_list_num[j]] ) 
                
        return  Key_Val_List(cut_key_list , matrix)

    #特定列の抽出
    def get_key_col(self, target_key):

        ret_col_num = -1
        find = False
        for j in range(len(self.key_list)):
            if(self.key_list[j] == target_key):
                ret_col_num = j
                find = True
                break
                
        if(find == False):
             #print(self.key_list)
             print("could not key about "  + target_key )
             exit(-1)

        return  ret_col_num

    """
     #特定列番号を抽出して返す
    """
    def get_col(self , col_list):        
        matrix = []
        for i in range(len(self.val_matrix)):
            matrix.append([])
            for j in range(len(col_list)):
                matrix[len(matrix) -1 ].append( self.val_matrix[i][col_list[j]] ) 
                
        return  matrix

    """
     #特定列番号を抽出して返す
    """
    def get_col_list(self , col_key_num:int):        
        matrix = []
        for i in range(len(self.val_matrix)):
            matrix.append( self.val_matrix[i][col_key_num] ) 
                
        return  matrix
    

"""
・csvファイルの読み込み
"""
def get_csv(file_path , has_title = True) -> Key_Val_List:    
    try:
        print("----read_file")
        f = open(file_path)
        lines2 = f.readlines() # 1行毎にファイル終端まで全て読む(改行文字も含まれる)
        f.close()
        print("----read_end_file")
    except:        
        import traceback
        traceback.print_exc()
        return
            
    key_list=[]
    matrix_list = []
    try:        
        for num in range(len(lines2)):
            lines2[num] = lines2[num].replace("\n" , "")
            
            if(num == 0 and has_title == True):             
                key_list = lines2[num].split(",")
            else:                
                data_list = lines2[num].split(",")
                matrix_list.append([])
                for i in range(len(data_list)):
                    try:
                        val = float(data_list[i])
                        matrix_list[len(matrix_list)-1].append(val)
                    except:
                        matrix_list[len(matrix_list)-1].append(data_list[i])
                        
                        
    except:
        import traceback
        traceback.print_exc()
        exit(0)
        pass

    return Key_Val_List( key_list , matrix_list)



"""
 VBOファイルの読み込み
"""
def get_vbo(file_path , has_title = False , modify_time = True) -> Key_Val_List:    
    try:
        print("----read_file")
        f = open(file_path)
        lines2 = f.readlines() # 1行毎にファイル終端まで全て読む(改行文字も含まれる)
        f.close()
        print("----read_end_file")
    except:        
        import traceback
        traceback.print_exc()
        return
            
    key_list=[]
    matrix_list = []
    try:        
        for num in range(len(lines2)):
            lines2[num] = lines2[num].replace("\n" , "")
            
            if(num == 0 and has_title == True):             
                key_list = lines2[num].split(" ")
            else:                
                data_list = lines2[num].split(" ")
                matrix_list.append([])
                for i in range(len(data_list)):
                    try:
                        val = float(data_list[i])
                        matrix_list[len(matrix_list)-1].append(val)
                    except:
                        matrix_list[len(matrix_list)-1].append(data_list[i])
    except:
        import traceback
        traceback.print_exc()
        exit(0)
        pass

    target_date = None
    if(matrix_list[0][0] == "File" ):
        target_date = matrix_list[0][3]

    column_start = -1
    for i in range(len(matrix_list)):
        if(matrix_list[i][0] == "[column" ):
            column_start = i+1
            break
    
    if(column_start != -1):
        for j in range(len(matrix_list[column_start])):
            if(matrix_list[column_start][j] != ""):
                print(matrix_list[column_start][j])
                key_list.append(matrix_list[column_start][j])
    key_list.append("")
    
    data_start = -1
    for i in range(column_start , len(matrix_list)):
        if(matrix_list[i][0] == "[data]"):
            data_start = i+1
            break

    val_matrix_list = []
    for i in range(data_start,  len(matrix_list)):
        size =len(val_matrix_list)
        val_matrix_list.append([])        
        for j in range(len(matrix_list[i])):
            val_matrix_list[size].append(matrix_list[i][j])           

    #timekeyを探索
    for i in range(len(key_list)):
        if(key_list[i] == "time"):
            time_key = i
            break

    if(modify_time == True):
        for i in range(len(val_matrix_list)):
            time_str = val_matrix_list[i][time_key]
            #print(target_date + "/" + str(time_str))
            dt = datetime.strptime( target_date + "/" + str(time_str)  , '%d/%m/%Y/%H%M%S.%f')
            
            #print(int((dt.timestamp() + 32400)*1000000))
            val_matrix_list[i][time_key] = int((dt.timestamp() + 32400)*1000000) 

    limit_key_list = ["long" , "lat" , "time" , "velocity","heading"  , "Range-tg1","LngRsv-tg1"  , "LatRsv-tg1" , "RelSpd-tg1" ]
    limit_key_col_list = []
    for i in range(len(limit_key_list)):
        for j in range(len(key_list)):
            if(key_list[j] == limit_key_list[i]):
                limit_key_col_list.append(j)
                break
    
    limit_val_matrix_list = []
    for i in range(len(val_matrix_list)):
        size = len(limit_val_matrix_list)
        limit_val_matrix_list.append([])
        
        for j in range(len(limit_key_col_list)):            
            limit_val_matrix_list[size].append(val_matrix_list[i][limit_key_col_list[j]])        

    return Key_Val_List( limit_key_list , limit_val_matrix_list)



#file_path指定のcsvの書き込み
#表示用2次元配列を書き込み
def write_csv_file(file_path , array2d ):
    
    with open(file_path, 'w') as f:
        writer = csv.writer(f, lineterminator='\n') # 改行コード（\n）を指定
        for row in array2d:
            if(len(row) != 0):
                writer.writerow(row) # 2次元配列も書き込める
        print("save" + file_path)
