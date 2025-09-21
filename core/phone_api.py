import requests
from abc import ABC, abstractmethod
import random

class BasePhoneAPI(ABC):
    def __init__(self, api_key, base_url, service_id, carriers):
        self.api_key = api_key
        self.base_url = base_url
        self.service_id = service_id
        self.carriers = carriers
    @abstractmethod
    def check_balance(self):
        pass
    @abstractmethod
    def get_phone(self, service_id,carriers):
        pass

    @abstractmethod
    def get_code(self, order_id):
        pass


class Chaycodeso3(BasePhoneAPI):
    def check_balance(self):

        url = f"{self.base_url}?act=account&apik={self.api_key}"
        resp = requests.get(url)
        try:
            r = resp.json()

        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("ResponseCode") == 0:
            balance = r["Result"]["Balance"]
            return f"{balance} VNĐ"
        return None
    def get_phone(self, service_id,carriers):
        if carriers == "random":
            url = f"{self.base_url}?act=number&apik={self.api_key}&appId={service_id}"
        else:
            networkId = random.choice(carriers)
            url = f"{self.base_url}?act=number&apik={self.api_key}&appId={service_id}&carrier={networkId}"
        print(url)    
        resp = requests.get(url)
        try:
            r = resp.json()
        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("ResponseCode") == 0:
            return r["Result"]["Number"], r["Result"]["Id"]
        return None

    def get_code(self, order_id):
       
        url = f"{self.base_url}?act=code&apik={self.api_key}&id={order_id}"
        resp = requests.get(url)
        try:
            r = resp.json()

        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("ResponseCode") == 0:
           
            return r["Result"]["Code"]
        return None


class Otp365(BasePhoneAPI):
    def check_balance(self):
        url = f"{self.base_url}/getbalance?apiKey={self.api_key}"
        resp = requests.get(url)
        try:
            r = resp.json()
        except Exception as e:
            print("Không parse được JSON:", e)
            return None

        if r.get("status") == 1:
            balance = r.get("balance")
            return f"{balance} $"

        return None
    def get_phone(self, service_id,carriers):
        if carriers == "random":
            url = f"{self.base_url}/orderv2?apiKey={self.api_key}&serviceId={service_id}&sendSms=true"
        else:
            networkId = random.choice(carriers)
            url = f"{self.base_url}/orderv2?apiKey={self.api_key}&serviceId={service_id}&sendSms=true&networkId={networkId}"
        print(url)
        resp = requests.get(url)
        try:
            r = resp.json()
           
        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("status") == 1:
            return r.get("phone"), r.get("id")
        return None

    def get_code(self, order_id):
       
        url = f"{self.base_url}/ordercheck?apiKey={self.api_key}&id={order_id}"
        resp = requests.get(url)
        try:
            r = resp.json()
            print(r)
        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("status") == 1:
            code = r["data"]["code"]
            if len(code) in (7, 8):
                code = code[:6]
            return code
        return None

class Viotp(BasePhoneAPI):
    def check_balance(self):
        url = f"{self.base_url}/users/balance?token={self.api_key}"
        resp = requests.get(url)
        
        try:
            r = resp.json()
        except Exception as e:
            print("Không parse được JSON:", e)
            return None
       
        if r.get("status_code") == 200:
            balance = r["data"]["balance"]
            return f"{balance} VND"

        return None
    def get_phone(self, service_id,carriers):
        if carriers == "random":
            url = f"{self.base_url}/request/getv2?token={self.api_key}&serviceId={service_id}"
        else:
            networkId = random.choice(carriers)
            url = f"{self.base_url}/request/getv2?token={self.api_key}&serviceId={service_id}&network={networkId}"
     
        resp = requests.get(url)
        try:
            r = resp.json()
        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("status_code") == 200:
            return r["data"]["re_phone_number"], r["data"]["request_id"]
        return None

    def get_code(self, order_id):
        url = f"{self.base_url}/session/getv2?requestId={order_id}&token={self.api_key}"
        resp = requests.get(url)
        try:
            r = resp.json()

        except Exception as e:
            print("Không parse được JSON:", e)
            return None
        if r.get("status_code") == 200:
            print(r)
            return r["data"]["Code"]
        return None


# api = Otp365(api_key="f3bec5c1b465e785b916b53005636726", base_url="https://365otp.com/apiv1", service_id=957, carriers=["VINAPHONE"])
# # # bl=api.check_balance()
# # # print(bl)
# # phone , order_id = api.get_phone(api.service_id, api.carriers)
# # print(phone, order_id)
# code = api.get_code("38671502")
# print(code)

