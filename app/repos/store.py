
# Спільне сховище даних у пам'яті процесу.

bicycles: dict[int, dict] = {}
customers: dict[int, dict] = {}
rentals: dict[int, dict] = {}

counters = {
    "bicycle": 0,
    "customer": 0,
    "rental": 0,
}
