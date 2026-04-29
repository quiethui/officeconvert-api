import os,json,hashlib,random


#验证参数
def checkParam(params, check):
    for key in check:
        if (key not in params):
            return check[key]

def test1():
    return response('哈哈哈')

#响应
def response(info, data=None, status=0, outResponsePath=None):
    final_data = {
        'status': status,
        'info': info,
    }
    if data is not None:
        final_data['data'] = data

    response_data = json.dumps(final_data, ensure_ascii=False)

    if outResponsePath is not None:
          with open(outResponsePath, 'w', encoding='utf-8') as file:
              file.write(response_data)

    return response_data

#获取8位随机值
def md5_8bit(id=0):
    data = format(id) + format(random.randint(0, 9999999999))
    # 生成MD5哈希值
    md5_hash = hashlib.md5(data.encode()).hexdigest()
    # 将哈希值分为4段，每段8位
    segments = [md5_hash[i:i+8] for i in range(0, 32, 8)]
    # 从4个段中随机选择一个作为最终的8位哈希值
    final_hash = segments[random.randint(0,3)]
    return final_hash