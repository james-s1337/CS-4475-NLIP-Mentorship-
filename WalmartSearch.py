# https://stackoverflow.com/questions/68992032/scrape-walmart-search-results-python helped me figure out how to make search request for Walmart
# Prints all the products found on walmart.ca with a specified product name on the first page
# Must install bs4 -> BeautifulSoup and requests to work
from bs4 import BeautifulSoup  # For parsing HTML
import requests  # For getting into Walmart and using its search function
import json  # For formatting the data so it is easy to read/extract info
from urllib.parse import quote  # Proper formatting of link

headers = {"user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0.0.0 Safari/537.36"}  # Extracted through network tab


def search_product(product_name):
    try:
        url = 'https://www.walmart.ca/search?query=' + quote(product_name)

        r = requests.get(url, headers=headers)  # Pretend to be browser, prevent Walmart from flagging us as a bot
        soup = BeautifulSoup(r.text, 'html.parser')  # No need to install lxml (html.parser), parse HTML

        data_script = soup.find("script", id="__NEXT_DATA__")  # Find where the page JSON data is stored in the HTML code (where id is __NEXT_DATA__ for Walmart)
        data = json.loads(data_script.string)  # Load JSON data of the page, easy extraction of products
        # Navigate into JSON structure (get all items that correspond to product blocks, ads may be mixed in)
        items = data["props"]["pageProps"]["initialData"]["searchResult"]["itemStacks"][0]["items"]  # Find specific elements that relate to the search result

        products_in_stock = []
        products_out_of_stock = []
        # Get only product blocks, format them
        for item in items:
            name = item.get("name")

            price_info = item.get("priceInfo", {})
            current_price = price_info.get("linePrice")

            order_min = str(item.get("orderMinLimit"))
            order_max = str(item.get("orderLimit"))
            availability = str(item.get("availabilityStatusDisplayValue"))

            rating_info = item.get("rating", {})
            average_rating = str(rating_info.get("averageRating"))
            review_count = str(rating_info.get("numberOfReviews"))

            product_canonical_link = item.get("canonicalUrl")
            product_link = "https://www.walmart.ca"
            if product_canonical_link:
                product_link = product_link + product_canonical_link

            if name and current_price and product_canonical_link and availability:  # only keep real products
                # print(item)
                product = {
                        "Name": name,
                        "Price": current_price,
                        "Min Order Quantity": order_min,
                        "Max Order Quantity": order_max,
                        "Availability": availability,
                        "Rating": average_rating,
                        "Review Count": review_count,
                        "Link": product_link
                     }
                if str.lower(availability) == "in stock":
                    products_in_stock.append(product)
                else:
                    products_out_of_stock.append(product)

        # How many products that were on the first page
        print("Number of products in stock: " + str(len(products_in_stock)))
        # Print out all products found on the first page
        print("PRODUCTS IN STOCK:\n")
        for p in products_in_stock:
            for attribute in p:
                print(attribute + ": " + p[attribute])
            print()

        print("-------------------------------------------------------------------------------------------------------\n")

        print("Number of products out stock: " + str(len(products_out_of_stock)))
        print("PRODUCTS OUT OF STOCK:\n")
        for p in products_out_of_stock:
            for attribute in p:
                print(attribute + ": " + p[attribute])
            print()

        # If you want more pages, just ask and add next page to url and redo this process with that page (ex. &page2)
    except Exception as e:
        print(e)


# Search loop
if __name__ == "__main__":
    searching = 'y'
    while searching == 'y':
        product_desc = input("Enter the name of the product: ")
        search_product(product_desc)

        user_input = input("Perform another search? (y/n): ")
        searching = user_input[0].lower()
        while searching != 'y' and searching != 'n':
            searching = input("Perform another search? (y/n): ")

    print("Thank you for shopping at Walmart!")
