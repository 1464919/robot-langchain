import os.path

from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path
from utils.logger_handler import logger
rag=RagSummarizeService()
user_id=["U001"]
month_arr=["2024-03"
           ]
external_data={}
@tool(description="从向量存储中检索参考资料")
def rag_summarize(query:str)->str:
    return rag.rag_summarize(query)
@tool(description="获取城市中的天气，以消息字符串形式返回")
def get_weather(city:str)->str:
    return f"城市{city}天气为晴天。气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时将与概率极低"
@tool(description="获取城市名称，以纯字符串形式返回")
def get_user_location()->str:
    return random.choice(["北京","上海","深圳","广州"])
@tool(description="查询城市的综合信息，包括空气质量、常见户型、地板类型、灰尘程度等，用于判断扫地机器人的适用性和使用建议")
def get_city_info(city:str)->str:
    city_db = {
        "北京": "城市：北京 | 常见户型：三室两厅（100-140㎡）| 常见地板：木地板/地砖混合 | 空气质量：一般，春季沙尘较多 | 灰尘程度：中高 | 建议：推荐大吸力型号，沙尘季节需增加清扫频次",
        "上海": "城市：上海 | 常见户型：两室一厅/两室两厅（70-100㎡）| 常见地板：木地板为主 | 空气质量：良好 | 灰尘程度：中等 | 建议：湿度较高，关注拖地功能和水箱容量，注意防潮",
        "深圳": "城市：深圳 | 常见户型：两室一厅（60-90㎡）| 常见地板：瓷砖为主 | 空气质量：优 | 灰尘程度：较低 | 建议：气候潮湿，选择带烘干功能的型号，注重除湿和防霉",
        "广州": "城市：广州 | 常见户型：两室一厅/三室一厅（80-120㎡）| 常见地板：瓷砖为主 | 空气质量：良好 | 灰尘程度：中等 | 建议：回南天潮湿严重，注重拖地烘干和智能分区清扫功能",
        "成都": "城市：成都 | 常见户型：三室两厅（90-130㎡）| 常见地板：木地板/地砖混合 | 空气质量：一般，冬季雾霾较重 | 灰尘程度：中等 | 建议：注意HEPA滤网等级，雾霾天减少开窗",
        "杭州": "城市：杭州 | 常见户型：两室两厅/三室一厅（80-120㎡）| 常见地板：木地板为主 | 空气质量：良好 | 灰尘程度：中等 | 建议：梅雨季节湿度大，关注拖地功能和智能水量控制",
        "武汉": "城市：武汉 | 常见户型：三室两厅（100-140㎡）| 常见地板：木地板/瓷砖混合 | 空气质量：一般 | 灰尘程度：中等 | 建议：夏季高温潮湿，选择大容量尘盒和水箱的型号",
        "重庆": "城市：重庆 | 常见户型：三室一厅/两室两厅（80-110㎡）| 常见地板：瓷砖/木地板混合 | 空气质量：良好 | 灰尘程度：较低 | 建议：地形起伏大，注重越障和爬坡能力，关注地毯识别功能",
    }
    city_lower = city.strip()
    for key in city_db:
        if key == city_lower or key in city_lower or city_lower in key:
            return city_db[key]
    return f"城市：{city} | 暂无该城市的详细数据，建议参考通用扫地机器人选购和使用指南"
@tool(description="获取用户的id,以纯字符串形式返回")
def get_user_id():
    return random.choice(user_id)
@tool(description="获取当前月份,以纯字符串形式返回")
def get_current_month()->str:
    return random.choice(month_arr)
def generate_external_data():
    if not external_data:
        external_data_path=get_abs_path(agent_conf['external_data_path'])
        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"外部数据文件{external_data_path}不存在")
        with open(external_data_path,"r",encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                arr:list[str]=line.strip().split(",")
                user_id:str=arr[0]
                feature:str=arr[1]
                efficiency:str=arr[2]
                consumables:str=arr[3]
                comparison:str=arr[4]
                time:str=arr[5]
                if user_id not in external_data:
                    external_data[user_id]={}
                external_data[user_id][time]={
                    "特征":feature,
                    "效率":efficiency,
                    "耗材":consumables,
                    "对比":comparison,
                }


@tool(description="从外部系统中获取用户的使用记录,以纯字符串形式返回，如果未检索到，返回空")
def fetch_external_data(user_id:str,month:str)->str:
    generate_external_data()
    try:
        return external_data[user_id][month]
    except KeyError:
        logger.warning(f"[fetch_external_data]未能检索到用户：{user_id}在{month}的使用记录")
        return ""




if __name__=='__main__':
    print(fetch_external_data.invoke({"user_id":"U006","month":"2024-05"}))
