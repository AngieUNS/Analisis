import requests
from bs4 import BeautifulSoup
import json
import time

def get_products_from_pages(start_url, num_pages):
    all_products_data = []

    session = requests.Session()

    for page_num in range(1, num_pages + 1):
        url = f'{start_url}&page={page_num}'

        try:
            response = session.get(url)
            response.raise_for_status()  # Raise an error if the request was unsuccessful

            html_content = response.text
            soup = BeautifulSoup(html_content, 'lxml')

            products = soup.find_all('div', class_='catalog-product-details')

            for product in products:
                brand_element = product.find('div', class_='brand-logo')
                brand = brand_element.text.strip() if brand_element else None
                name = product.find('div', class_='catalog-product-details__name').text.strip()

                price_element = product.find('li', class_='catalog-prices__list-price')
                price_original = float(price_element.text.replace('S/', '').replace(',', '').strip()) if price_element else None

                discount_element = product.find('div', class_='catalog-product-details__discount-tag')
                discount = discount_element.text.strip() if discount_element else None

                price_element = product.find('li', class_='catalog-prices__offer-price')
                price_discounted = float(price_element.text.replace('S/', '').replace(',', '').strip()) if price_element else None

                keywords = ['bluetooth', 'wireless', 'airpods', 'inalambricos']
                conexion = 'BLUETOOTH' if any(keyword in name.lower() for keyword in keywords) else 'NO ESPECIFICA'

                # Extract shipping options using a conditional expression
                shipping_options = product.find('div', class_='emblem emblem--dispatch catalog')
                shipping = shipping_options.text.strip() if shipping_options else 'NO ESPECIFICA'

                product_data = {
                    'Marca': brand,
                    'Nombre': name,
                    'PrecioNormal': price_original,
                    'Descuento': discount,
                    'PrecioFinal': price_discounted,
                    'Conexion': conexion,
                    'Envio': shipping,
                }

                all_products_data.append(product_data)

            time.sleep(2)  # A delay of 2 seconds between requests
        except requests.exceptions.RequestException as e:
            print(f"Error en la página {page_num}: {e}")

    return all_products_data

url = 'https://simple.ripley.com.pe/tecnologia/audio/audifonos?s=mdco'
cantidad_paginas = 44

all_products_data = get_products_from_pages(url, cantidad_paginas)

for product_data in all_products_data:
    print("Marca:", product_data['Marca'])
    print("Nombre:", product_data['Nombre'])
    print("Precio Original:", product_data['PrecioNormal'])
    print("Descuento:", product_data['Descuento'])
    print("PrecioFinal:", product_data['PrecioFinal'])
    print("Conexion:", product_data['Conexion'])
    print("Envio:", product_data['Envio'])
    print()

filename = 'productos_audifonos.json'
with open(filename, 'w', encoding='utf-8') as jsonfile:
    json.dump(all_products_data, jsonfile, ensure_ascii=False, indent=4)
