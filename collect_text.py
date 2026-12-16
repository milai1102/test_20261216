import os
import json
import sys
import random
import os
import re
import argparse

def write_list_to_file_line_by_line(data_list, filename):
  """
  將列表中的每個元素寫入檔案的一行。

  Args:
    data_list: 要寫入的列表。
    filename: 檔案名稱（字串）。
  """
  try:
    with open(filename, 'w', encoding='utf-8') as f:
      for item in data_list:
        f.write(str(item) + '\n')  # 將元素轉為字串並加上換行符號
    print(f"列表已成功寫入檔案：{filename}")
  except Exception as e:
    print(f"寫入檔案時發生錯誤：{e}")

def read_text_file_as_list(fname) :

    texts_list = []
    try:
        with open(fname, 'r', encoding='utf-8') as f:
            for line in f :
                texts_list.append( line.replace('\n','') )

    except FileNotFoundError:
        print(f"File not found %s" % fname)
    except Exception as e:
        print(f"Error occur during reading the file：{e}")
    
    return texts_list

def get_files_in_directory(directory_path, endswith):
    """
    讀取指定目錄及其子目錄下的所有檔案名稱和完整路徑。

    Args:
        directory_path (str): 要讀取的目錄路徑。

    Returns:
        list: 一個包含字典的列表，每個字典有 'name' (檔案名稱) 和 'path' (完整路徑)。
              如果目錄不存在或沒有檔案，則回傳空列表。
    """
    file_list = []
    
    # 檢查目錄是否存在
    if not os.path.isdir(directory_path):
        print(f"錯誤：目錄 '{directory_path}' 不存在。")
        return []

    # 遍歷目錄及其子目錄
    for root, _, files in os.walk(directory_path):
        for file in files:
            if file.endswith(endswith) :
                file_name = file
                full_path = os.path.join(root, file)
                N = len(full_path)
                n = len(file_name)
                m = len(directory_path)
                sub_path = full_path[m:N-n]
                file_list.append({'name': file_name, 'full_path': full_path, 'sub_path':sub_path})
            
    return file_list

def is_all_chinese_regex(text):
    """
    判斷一個字串是否全部由中文字元組成。
    
    Args:
        text (str): 待檢查的字串。
        
    Returns:
        bool: 如果字串為空，回傳 False。如果字串中所有字元都在中文範圍內，回傳 True；
              否則回傳 False。
    """
    if not text: # 處理空字串的情況
        return False
    
    # 檢查字串是否只包含中文字元 (U+4E00 到 U+9FFF)
    # ^ 匹配字串的開始
    # [\u4e00-\u9fff] 匹配任何一個中文字元
    # + 匹配一個或多個前面的表達式 (即一個或多個中文字元)
    # $ 匹配字串的結束
    return bool(re.fullmatch(r'[\u4e00-\u9fff]+', text))

# --- 使用範例 ---
if __name__ == "__main__":

    # 1. 創建 ArgumentParser 物件
    # description 會顯示在 --help 訊息的開頭
    parser = argparse.ArgumentParser(description="")

    parser.add_argument('--path', type=str, default='.', help='指定目錄')
    parser.add_argument('--endswith', type=str, default='text.txt', help='指定目錄')
    parser.add_argument('--min', type=int, default=0, help='最短字數')
    parser.add_argument('--max', type=int, default=10, help='最長字數')
    parser.add_argument('--max_repeat', type=int, default=5, help='語句最多重複次數')
    parser.add_argument('--reject_tag', type=str, default='smartspeaker', help='跳過的目錄')

    # 3. 解析命令列引數
    args = parser.parse_args()

    test_directory = args.path
    endswith = args.endswith
    min_words = args.min
    max_words = args.max
    max_repeat = args.max_repeat
    reject_tag = args.reject_tag

    print('Path: %s' % test_directory)
    print('Files endswith: %s' % endswith)
    print('Min & Max words:(%d, %d)' % (min_words, max_words))

    new_texts = []
    high_freq_texts = {}
    total_cnt = 0
    found_files = get_files_in_directory(test_directory,endswith)
    if found_files:
        print(f"在目錄 '{test_directory}' 中找到 %d 個 %s 檔案：" % (len(found_files), endswith) )
        for f in found_files:
            if reject_tag in f['full_path'] :
                continue
            data = read_text_file_as_list( f['full_path'] )
            # filter the length 
            cnt = 0
            for item in data :
                if ' ' in item :
                    items = item.split()
                    
                    if len( items ) == 1 : 
                        continue

                    key = items[0]
                    text = ''.join(items[1:])
                    t = len(text)
                    if t >= min_words and t<= max_words :
                        if is_all_chinese_regex( text ) :
                            cnt = cnt + 1
                            total_cnt = total_cnt + 1

                            if text not in high_freq_texts: 
                                high_freq_texts[text] = 1
                            else :
                                high_freq_texts[text] = high_freq_texts[text] + 1

                            if high_freq_texts[text] <= max_repeat :
                                new_texts.append( 's%06d_%s %s' % (total_cnt, key, text) )

            print( 'cnt: %d, lines: %s, file: %s' % (cnt, len(data), f['full_path']) )
        
        write_list_to_file_line_by_line( new_texts, './result.txt')
        print('Total lines: %d' % len(new_texts))

    else:
        print(f"在目錄 '{test_directory}' 中沒有找到檔案或目錄不存在。")


