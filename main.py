import random

class GasStation:
    def __init__(self, location: str, season: str, time_of_day: str, weather: str):
        self.location = location        # например: "city", "suburb", "highway"
        self.season = season            # "summer", "winter", "spring", "autumn"
        self.time_of_day = time_of_day  # "morning", "day", "evening", "night"
        self.weather = weather          # "sunny", "rain", "snow", "storm"
    
    def __repr__(self):
        return f"<GasStation {self.location}, {self.season}, {self.time_of_day}>"

class Client:
    def __init__(self, avg_price: float, responsiveness: float, error_margin: float):
        self.avg_price = avg_price              # средняя сумма покупки
        self.responsiveness = responsiveness    # готовность "повестись" на акцию (0–100)
        self.error_margin = error_margin        # индивидуальная погрешность восприятия
        self.payment_power = 1.0                # коэффициент платёжеспособности (множитель)

    def adjust_payment_power(self, coefficient: float):
        """Изменяет коэффициент платёжеспособности клиента"""
        self.payment_power *= coefficient

    def __repr__(self):
        return (f"<Client avg_price={self.avg_price:.2f}, "
                f"resp={self.responsiveness:.1f}, err={self.error_margin:.2f}, "
                f"pay_power={self.payment_power:.2f}>")

class ClientFactory:
    def __init__(self, station: GasStation):
        self.station = station

    def generate_client(self):
        """Создаёт нового клиента на основе параметров заправки"""
        base_price = self._base_price_by_location()
        base_resp = self._base_responsiveness_by_season()
        base_factors = self._any_factors()
        error = random.uniform(-5, 5)

        # Немного варьируем базу
        avg_price = base_price + random.uniform(-10, 10)
        responsiveness = max(0, min(100, base_resp + error))

        # Погрешность может зависеть от локации (например, больше у "highway")
        error_margin = abs(error) * (1.2 if self.station.location == "highway" else 1.0)

        return Client(avg_price, responsiveness, error_margin)

    def _base_price_by_location(self):
        """Простая зависимость цены от локации"""
        if self.station.location == "city":
            return 50
        elif self.station.location == "suburb":
            return 40
        elif self.station.location == "highway":
            return 60
        else:
            return 45

    def _any_factors(self):
        if self.station.weather == "sunny":
            return 50 
        if self.station.weather == "rain":
            return 20 
        if self.station.weather == "storm":
            return 10 
        if self.station.weather == "snow":
            return 30 
        
    def _base_responsiveness_by_season(self):
        """Простая зависимость восприимчивости к акциям от времени года"""
        match self.station.season:
            case "summer":
                return 60
            case "winter":
                return 50
            case "spring":
                return 70
            case "autumn":
                return 55
            case _:
                return 50

# === Пример использования ===
if __name__ == "__main__":
    station = GasStation("city", "summer", "day")
    factory = ClientFactory(station)

    clients = [factory.generate_client() for _ in range(5)]
    for c in clients:
        print(c)

    # Изменим коэффициент платёжеспособности одного клиента
    clients[0].adjust_payment_power(1.1)
    print("После изменения платёжеспособности:")
    print(clients[0])
   
