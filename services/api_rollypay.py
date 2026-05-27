from rollypay import RollyPayClient
from rollypay.exceptions import RollyPayError

client = RollyPayClient(api_key="Y0MwO6mJHStv92e-NQb47Bhk47n-r8FzyGt90ku7OXU")

# Создание платежа
try:
    payment = client.payments.create(
        amount="1500.00",
        order_id="order_12345",
        payment_method="sbp",
        description="Оплата заказа #12345",
        customer_id="user@example.com",
        redirect_url="https://t.me/noproblem_vpn_bot/",
    )
    print(payment)
    print(f"ID платежа: {payment['payment_id']}")
    print(f"Ссылка на оплату: {payment['pay_url']}")
except Exception as e:
    print(f"Ошибка: {e}")