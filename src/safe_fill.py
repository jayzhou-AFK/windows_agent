#重试机制
import openai
import time

def safe_fill(func, *args, retries=2, wait=2, **kwargs):
    """万用安全重试机制
    自动测试API超时/限流
    返回信息（成功/失败）
    """
    last_none=None
    for ai in range(retries+1):
        try:
            result=func(*args, **kwargs)
            return result,True,None
        except openai.APITimeoutError as e:
            last_none=f"API超时，第{ai+1}次重试"
        except openai.RateLimitError as e:
            last_none=f"额度不足，第{ai+1}次重试"
        except openai.APIConnectionError as e:
            last_none=f"API连接错误，第{ai+1}次重试"
        except openai.APIError as e:
            last_none=f"API错误"
            break
        except Exception as e:
            last_none=f"未知错误"
            break
        if ai<retries:
            time.sleep(wait*(ai+1))
    return None,False,last_none
