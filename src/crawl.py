# export_multiple_keywords_slow_safe_v11.py
import asyncio
import csv
import random
from urllib.parse import quote
from playwright.async_api import async_playwright

KEYWORDS_LIST = [
    "Canxi",
    "Omega 3",
    "Kẽm",
    "Sắt",
    "Kem chống nắng",
    "Thuốc nhỏ mắt",
    "Sữa rửa mặt",
    "Men vi sinh",
    "Dung dịch vệ sinh",
    "Vitamin C"
]

async def scrape_keyword(context, keyword, global_master_list):
    page = await context.new_page()
    await page.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    encoded_keyword = quote(keyword)
    search_url = f"https://nhathuoclongchau.com.vn/tim-kiem?s={encoded_keyword}"
    
    print(f"\n🐢 [PIPELINE CHẬM & KỸ] Bắt đầu cào cho từ khóa: '{keyword}'...")
    
    extracted_products = {}
    total_expected = None

    async def handle_response(response):
        nonlocal total_expected
        if ("search" in response.url or "product" in response.url) and response.status == 200:
            try:
                content_type = response.headers.get("content-type", "")
                if "application/json" in content_type:
                    data = await response.json()
                    
                    if isinstance(data, dict):
                        for total_key in ["total", "totalCount", "count", "total_count"]:
                            if total_key in data and isinstance(data[total_key], int):
                                total_expected = data[total_key]

                    items = []
                    if isinstance(data, dict):
                        for key in ["products", "data", "items", "result"]:
                            if key in data and isinstance(data[key], list):
                                items = data[key]
                                break
                    elif isinstance(data, list):
                        items = data

                    if items:
                        count_added = 0
                        for item in items:
                            if not isinstance(item, dict):
                                continue
                            sku = item.get("sku", "") or item.get("id", "")
                            if not sku:
                                continue
                                
                            web_name = item.get("webName", "") or item.get("name", "")
                            brand = item.get("brand", "")
                            
                            # --- XỬ LÝ DANH MỤC CHI TIẾT ---
                            category_data = item.get("category")
                            category_name = ""
                            if isinstance(category_data, list) and len(category_data) > 0:
                                valid_cats = [c for c in category_data if isinstance(c, dict) and "name" in c]
                                if valid_cats:
                                    valid_cats.sort(key=lambda x: x.get("level", 0), reverse=True)
                                    category_name = valid_cats[0].get("name", "")
                            elif isinstance(category_data, dict):
                                category_name = category_data.get("name", "")
                            elif isinstance(category_data, str):
                                category_name = category_data
                            
                            if not category_name:
                                category_name = keyword

                            # Xử lý đường dẫn sản phẩm
                            slug = item.get("slug", "")
                            product_url = f"https://nhathuoclongchau.com.vn/{slug}" if slug else ""

                            # --- BÓC TÁCH GIÁ AN TOÀN ---
                            price = 0
                            prices_info = item.get("prices", [])
                            if isinstance(prices_info, list) and len(prices_info) > 0:
                                target_price_obj = None
                                for p_obj in prices_info:
                                    if isinstance(p_obj, dict) and p_obj.get("isDefault", True):
                                        target_price_obj = p_obj
                                        break
                                if not target_price_obj:
                                    target_price_obj = prices_info[0]
                                    
                                if isinstance(target_price_obj, dict):
                                    price = target_price_obj.get("finalPrice", 0) or target_price_obj.get("price", 0)
                            
                            if not price:
                                raw_price = item.get("price")
                                if isinstance(raw_price, dict):
                                    price = raw_price.get("finalPrice", 0) or raw_price.get("price", 0)
                                elif isinstance(raw_price, (int, float)):
                                    price = raw_price

                            if not price:
                                price = item.get("finalPrice", 0)

                            # Xuất xứ thương hiệu quốc gia
                            brand_origin = item.get("brandOriginBadges", {})
                            origin_name = brand_origin.get("attributeName", "") if isinstance(brand_origin, dict) else ""

                            # --- BÓC TÁCH QUY CÁCH ---
                            specification = item.get("specification", "")
                            if not specification:
                                specification = item.get("productSpecs", "")
                            if not specification:
                                if isinstance(prices_info, list) and len(prices_info) > 0:
                                    first_p = prices_info[0]
                                    if isinstance(first_p, dict):
                                        unit_name = first_p.get("measureUnitName", "")
                                        if unit_name:
                                            specification = f"Đơn vị: {unit_name}"

                            # --- BÓC TÁCH THÀNH PHẦN ---
                            ingredients = item.get("ingredients", "")
                            if not ingredients:
                                ingredients = ""

                            # --- LOGIC LÀM GIÀU DỮ LIỆU THÔNG MINH ---
                            if sku not in extracted_products:
                                extracted_products[sku] = {
                                    "Từ khóa": keyword,
                                    "SKU": sku,
                                    "Tên sản phẩm": web_name,
                                    "Thương hiệu": brand,
                                    "Xuất xứ": origin_name,
                                    "Giá bán (VNĐ)": price,
                                    "Quy cách": specification,
                                    "Thành phần": ingredients,
                                    "Danh mục": category_name,
                                    "Đường dẫn": product_url
                                }
                                count_added += 1
                            else:
                                existing = extracted_products[sku]
                                if not existing["Thành phần"] and ingredients:
                                    existing["Thành phần"] = ingredients
                                if not existing["Quy cách"] and specification:
                                    existing["Quy cách"] = specification
                                if (not existing["Giá bán (VNĐ)"] or existing["Giá bán (VNĐ)"] == 0) and price:
                                    existing["Giá bán (VNĐ)"] = price
                                if not existing["Xuất xứ"] and origin_name:
                                    existing["Xuất xứ"] = origin_name
                                if not existing["Thương hiệu"] and brand:
                                    existing["Thương hiệu"] = brand
                                
                        if count_added > 0:
                            target_str = f" / {total_expected}" if total_expected else ""
                            print(f"🎯 [{keyword}] Đã bắt thêm {count_added} sản phẩm | Tổng: {len(extracted_products)}{target_str}")
            except Exception:
                pass

    page.on("response", handle_response)

    try:
        await page.goto(search_url, wait_until="domcontentloaded", timeout=60000)
        
        # Chờ mạng rảnh rỗi lâu hơn để vét sạch dữ liệu ban đầu
        try:
            await page.wait_for_load_state("networkidle", timeout=15000)
        except Exception:
            pass
            
        # Nghỉ thong thả 6 đến 9 giây cho từ khóa đầu tiên và các từ khóa khác
        await asyncio.sleep(random.uniform(6, 9))
        
        max_attempts = 40  
        no_new_count = 0
        last_count = 0

        for step in range(max_attempts):
            if total_expected and len(extracted_products) >= total_expected:
                break

            try:
                load_more_btn = page.locator("button").filter(has_text="Xem thêm")
                if await load_more_btn.count() > 0 and await load_more_btn.first.is_visible():
                    await load_more_btn.first.scroll_into_view_if_needed()
                    await asyncio.sleep(random.uniform(1.5, 2.5)) # Dừng lại ngắm nút một chút
                    await load_more_btn.first.click()
                    await asyncio.sleep(random.uniform(4, 6)) # Chờ load nội dung chậm rãi, chống mất gói tin API
                else:
                    await asyncio.sleep(3)
            except Exception:
                pass

            current_count = len(extracted_products)
            if current_count == last_count:
                no_new_count += 1
                if no_new_count >= 5:
                    break
            else:
                no_new_count = 0
                last_count = current_count
            
    except Exception as e:
        print(f"⚠️ Lỗi khi cào từ khóa '{keyword}': {e}")
    finally:
        await page.close()

    product_list = list(extracted_products.values())
    if product_list:
        safe_name = keyword.lower().replace(" ", "_")
        filename = f"longchau_{safe_name}_{len(product_list)}sp.csv"
        keys = ["Từ khóa", "SKU", "Tên sản phẩm", "Thương hiệu", "Xuất xứ", "Giá bán (VNĐ)", "Quy cách", "Thành phần", "Danh mục", "Đường dẫn"]
        
        with open(filename, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(product_list)
            
        print(f"✨ [XONG] Đã lưu file lẻ: {filename}")
        global_master_list.extend(product_list)
    else:
        print(f"❌ Không bắt được sản phẩm nào cho từ khóa: {keyword}")

async def main():
    global_master_list = []

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage"
            ]
        )
        
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            viewport={"width": 1280, "height": 800}
        )

        for kw in KEYWORDS_LIST:
            await scrape_keyword(context, kw, global_master_list)
            
            # Thời gian nghỉ cực kỳ thong thả giữa các từ khóa (8 đến 12 giây)
            rest_time = random.uniform(8, 12)
            print(f"☕ Thong thả nghỉ ngơi {rest_time:.1f} giây trước khi sang từ khóa tiếp theo...\n")
            await asyncio.sleep(rest_time)

        await browser.close()

    if global_master_list:
        unique_master_dict = {}
        for item in global_master_list:
            sku = item["SKU"]
            if sku not in unique_master_dict:
                unique_master_dict[sku] = item
            else:
                existing = unique_master_dict[sku]
                if not existing["Thành phần"] and item["Thành phần"]:
                    existing["Thành phần"] = item["Thành phần"]
                if not existing["Quy cách"] and item["Quy cách"]:
                    existing["Quy cách"] = item["Quy cách"]
                if (not existing["Giá bán (VNĐ)"] or existing["Giá bán (VNĐ)"] == 0) and item["Giá bán (VNĐ)"]:
                    existing["Giá bán (VNĐ)"] = item["Giá bán (VNĐ)"]
                
        unique_master_list = list(unique_master_dict.values())
        master_filename = f"longchau_TAT_CA_SAN_PHAM_{len(unique_master_list)}sp.csv"
        keys = ["Từ khóa", "SKU", "Tên sản phẩm", "Thương hiệu", "Xuất xứ", "Giá bán (VNĐ)", "Quy cách", "Thành phần", "Danh mục", "Đường dẫn"]
        
        with open(master_filename, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(unique_master_list)
            
        print(f"\n🏆 [HOÀN TẤT TẤT CẢ] Đã gom và làm giàu dữ liệu trọn vẹn {len(unique_master_list)} sản phẩm vào file tổng: {master_filename}")

if __name__ == "__main__":
    asyncio.run(main())