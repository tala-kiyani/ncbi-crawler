import pandas as pd
import requests
from bs4 import BeautifulSoup

# مرحله 1: جستجوی همه سری‌های GEO برای یک ترم مشخص (یک صفحه)
def search_geo(term):
    base_url = "https://www.ncbi.nlm.nih.gov/gds/"
    url = f"{base_url}?term={term}&EntrezSystem2.PEntrez.Gds.Gds_ResultsPanel.Gds_DisplayBar.PageSize=10"
    
    response = requests.get(url)
    soup = BeautifulSoup(response.text, 'html.parser')

    series_links = []
    for link in soup.find_all('a', href=True):
        if '/geo/query/acc.cgi?acc=GSE' in link['href']:
            full_link = 'https://www.ncbi.nlm.nih.gov' + link['href']
            if full_link not in series_links:  # جلوگیری از تکرار
                series_links.append(full_link)
    
    return series_links

# مرحله 2: استخراج اطلاعات از سری GEO
def extract_series_info(series_url):
    response = requests.get(series_url)
    soup = BeautifulSoup(response.text, 'html.parser')

    # استخراج GSE ID از URL سری
    series_name = series_url.split('acc=')[-1]  # GSE ID استخراج شده از URL

    # استخراج اطلاعات سری
    tags = {
        'Series Name': series_name,
        'Series URL': series_url,
        'Status': 'unknown',
        'Title': 'unknown',
        'Organism': 'unknown',
        'Experiment type': 'unknown',
        'Summary': 'unknown',
        'Overall design': 'unknown',
        'Platforms': 'unknown',
        'Samples': 'unknown'
    }

    # استخراج اطلاعات کلیدی
    text_labels = ['Status', 'Title', 'Organism', 'Experiment type', 'Summary', 'Overall design']
    for tr in soup.find_all('tr'):
        tds = tr.find_all('td')  # دریافت همه <td> ها در این ردیف
        for label in text_labels:
            if label.lower() in tr.text.lower():
                if len(tds) > 1:  # بررسی وجود حداقل دو <td>
                    tags[label] = tds[1].text.strip()
                else:
                    tags[label] = 'unknown'  # اگر <td> دومی وجود ندارد، مقدار پیش‌فرض

    # استخراج اطلاعات پلتفرم
    platform = soup.find('td', string="Platforms (1)")
    if platform:
        tags['Platforms'] = platform.find_next('td').text.strip()

    # استخراج اطلاعات سمپل‌ها
    samples = []
    for link in soup.find_all('a', href=True):
        if 'GSM' in link.text:
            samples.append(link.text)
    tags['Samples'] = ', '.join(samples)
    
    return tags

# مرحله 3: اجرای کلی (جستجو و ذخیره تمام سری‌ها)
def create_excel(term):
    series_links = search_geo(term)
    
    if not series_links:
        print("هیچ سری مرتبطی یافت نشد.")
        return None
    
    all_series_info = []
    for series_link in series_links:
        series_info = extract_series_info(series_link)
        all_series_info.append(series_info)

    # ایجاد DataFrame و اضافه کردن ستون جدید برای بیماری
    df = pd.DataFrame(all_series_info)
    df['Disease'] = term  # اضافه کردن ستون "Disease" با مقدار نام بیماری

    # ذخیره اطلاعات همه سری‌ها در فایل اکسل
    file_name = f"{term}_geo_data.xlsx"
    df.to_excel(file_name, index=False)
    print(f"اطلاعات تمام سری‌ها در فایل '{file_name}' ذخیره شدند.")
    return file_name

# مرحله 4: پردازش و فیلتر داده‌ها
def filter_excel(file_name):
    # بارگذاری داده‌ها از فایل اکسل
    input_file = file_name

    # بارگذاری داده‌ها
    df = pd.read_excel(input_file)

    # نمایش لیست بیماری‌های یونیک از ستون 'Disease'
    unique_diseases = df['Disease'].dropna().unique()  # بیماری‌های یونیک
    print("لیست بیماری‌های موجود:")
    for idx, disease in enumerate(unique_diseases, 1):
        print(f"{idx}. {disease}")

    # دریافت ورودی کاربر برای انتخاب بیماری
    selected_idx = int(input(f"لطفاً شماره بیماری مورد نظر خود را انتخاب کنید (1-{len(unique_diseases)}): ")) - 1
    if selected_idx < 0 or selected_idx >= len(unique_diseases):
        print("ورودی نامعتبر است.")
        exit()
    selected_disease = unique_diseases[selected_idx]
    print(f"بیماری انتخاب شده: {selected_disease}")

    # فیلتر کردن داده‌ها بر اساس بیماری انتخاب شده
    filtered_df = df[df['Disease'] == selected_disease]

    # نمایش ارگانیسم‌های یونیک مرتبط با این بیماری
    unique_organisms = filtered_df['Organism'].dropna().unique()
    print("\nلیست ارگانیسم‌های موجود برای این بیماری:")
    for idx, organism in enumerate(unique_organisms, 1):
        print(f"{idx}. {organism}")

    # دریافت ورودی کاربر برای انتخاب ارگانیسم
    selected_organism_idx = int(input(f"لطفاً شماره ارگانیسم مورد نظر خود را انتخاب کنید (1-{len(unique_organisms)}): ")) - 1
    if selected_organism_idx < 0 or selected_organism_idx >= len(unique_organisms):
        print("ورودی نامعتبر است.")
        exit()
    selected_organism = unique_organisms[selected_organism_idx]
    print(f"ارگانیسم انتخاب شده: {selected_organism}")

    # فیلتر کردن داده‌ها بر اساس ارگانیسم انتخاب شده
    filtered_df = filtered_df[filtered_df['Organism'] == selected_organism]

    # دریافت ورودی کاربر برای نوع فیلتر (پوست یا خون)
    filter_type = input("آیا می‌خواهید بر اساس skin یا blood فیلتر کنید؟ (skin/blood): ").strip().lower()

    # فیلتر کردن داده‌ها بر اساس نوع فیلتر
    if filter_type == "skin":
        filtered_df = filtered_df[filtered_df['Summary'].str.contains('skin', case=False, na=False)]
    elif filter_type == "blood":
        filtered_df = filtered_df[filtered_df['Summary'].str.contains('blood', case=False, na=False)]
    else:
        print("ورودی نامعتبر است. فقط 'skin' یا 'blood' را وارد کنید.")
        exit()

    # نمایش لیست سری‌های فیلتر شده
    unique_series = filtered_df['Series Name'].dropna().unique()
    print("\nلیست سری‌های موجود برای این فیلتر:")
    for idx, series in enumerate(unique_series, 1):
        print(f"{idx}. {series}")

    """# دریافت ورودی کاربر برای انتخاب سری
    selected_series_idx = int(input(f"لطفاً شماره سری مورد نظر خود را انتخاب کنید (1-{len(unique_series)}): ")) - 1
    if selected_series_idx < 0 or selected_series_idx >= len(unique_series):
        print("ورودی نامعتبر است.")
        exit()
    selected_series = unique_series[selected_series_idx]
    print(f"سری انتخاب شده: {selected_series}")"""

# اجرای کلی کد (ایجاد اکسل و سپس پرسش و فیلتر)
if __name__ == "__main__":
    term = input("enter your disease:")  # جستجو برای سری‌های مرتبط با بیماری
    file_name = create_excel(term)
    if file_name:
        filter_excel(file_name)
import requests
from bs4 import BeautifulSoup
import pandas as pd

# مرحله 1: جستجوی همه سری‌های GEO برای یک ترم مشخص (یک صفحه)
def search_geo(series):
    base_url = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc="
    url = f"{base_url}{series}"
    return url

# مرحله 2: استخراج اطلاعات از سمپل
def extract_sample_info(sample_url, series_name, sample_name):
    response = requests.get(sample_url)
    soup = BeautifulSoup(response.text, 'html.parser')

    # استخراج اطلاعات سمپل
    tags = {
        'Series Name': series_name,  # نام سری از ورودی
        'Sample Name': sample_name,  # نام سمپل از ورودی
        'Status': 'unknown',
        'Title': 'unknown',
        'Sample type': 'unknown',
        'Source name': 'unknown',
        'Organism': 'unknown',
        'Extracted molecule': 'unknown',
        'Extraction protocol': 'unknown',
        'Library strategy': 'unknown',
        'Library source': 'unknown',
        'Library selection': 'unknown',
        'Instrument model': 'unknown',
        'Description': 'unknown',
        'Data processing': 'unknown',
        'Platform ID': 'unknown'
    }

    # استخراج اطلاعات کلیدی
    text_labels = ['Status', 'Title', 'Sample type', 'Source name', 'Organism', 
                   'Extracted molecule','Extraction protocol', 'Library strategy',
                    'Library source','Library selection','Instrument model', 
                   'Description', 'Data processing', 'Platform ID']
    for tr in soup.find_all('tr'):
        for label in text_labels:
            if label.lower() in tr.text.lower():
                tags[label] = tr.find_all('td')[1].text.strip()

    # استخراج ویژگی‌ها و ذخیره آنها در دیکشنری با کلیدهای مشخص
    characteristics_dict = {}
    characteristics_section = soup.find('td', string="Characteristics")
    if characteristics_section:
        characteristics = characteristics_section.find_next('td').decode_contents().strip().split('<br/>')
        for characteristic in characteristics:
            if characteristic.strip():  # جلوگیری از خطوط خالی
                key_value = characteristic.strip().split(':', 1)
                if len(key_value) == 2:
                    key = key_value[0].strip().replace(" ", "_")  # جایگزینی فاصله با زیرخط
                    value = key_value[1].strip()
                    characteristics_dict[f'Characteristics_{key}'] = value  # ساخت کلید مشخص

    return tags, characteristics_dict

# مرحله 3: اجرای کلی (ورود اطلاعات و ذخیره سمپل‌ها)
def main():
    number_of_series = int(input("چند سری را می‌خواهید بررسی کنید؟ "))
    all_series_info = []
    unique_characteristics = set()  # مجموعه‌ای برای ذخیره ویژگی‌های منحصر به فرد

    for _ in range(number_of_series):
        series_name = input("اسم سری را وارد کنید: ")
        series_url = search_geo(series_name)
        
        # در اینجا اطلاعات سمپل را از سری می‌گیریم
        response = requests.get(series_url)
        soup = BeautifulSoup(response.text, 'html.parser')

        # استخراج نام سمپل‌ها
        samples = []
        for link in soup.find_all('a', href=True):
            if 'GSM' in link.text:
                samples.append(link.text)

        # برای هر سمپل، اطلاعات را استخراج می‌کنیم
        for sample_name in samples:
            #print(f"پردازش سمپل: {sample_name} از سری: {series_name}")
            sample_info, characteristics_dict = extract_sample_info(f"https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc={sample_name}", series_name, sample_name)
            all_series_info.append(sample_info)
            unique_characteristics.update(characteristics_dict.keys())  # اضافه کردن ویژگی‌ها به مجموعه

            # اضافه کردن ویژگی‌های استخراج شده به دیکشنری اصلی
            sample_info.update(characteristics_dict)

    # ایجاد DataFrame از اطلاعات
    df = pd.DataFrame(all_series_info)

    # اضافه کردن ستون‌های منحصر به فرد برای ویژگی‌ها
    for char in unique_characteristics:
        df[char] = ""  # ایجاد ستون جدید

    # پر کردن ستون‌ها با داده‌های مناسب
    for i, sample_info in enumerate(all_series_info):
        for char in unique_characteristics:
            if char in sample_info:
                df.at[i, char] = sample_info[char]  # گرفتن مقدار

    # ذخیره اطلاعات همه سمپل‌ها در فایل اکسل
    writer = pd.ExcelWriter("geo_samples_data.xlsx", engine='xlsxwriter')
    df.to_excel(writer, index=False)

    # تنظیمات برای حفظ قالب بندی خط جدید در یک سلول در اکسل
    workbook = writer.book
    worksheet = writer.sheets['Sheet1']
    wrap_format = workbook.add_format({'text_wrap': True})
    worksheet.set_column('G:G', 30, wrap_format)  # ستون G که شامل "Characteristics" است

    writer.close()
    print("اطلاعات سمپل‌ها در فایل 'geo_samples_data.xlsx' ذخیره شدند.")

if __name__ == "__main__":
    main()
	


# بارگذاری فایل اکسل (جایگزین کنید با مسیر فایل خود)
file_path = "geo_samples_data.xlsx"  # مسیر فایل اکسل شما
df = pd.read_excel(file_path)

# تابع برای پیدا کردن ویژگی‌های پر شده برای هر سمپل در سری داده‌شده
def get_sample_features(df, series_name):
    # فیلتر کردن سمپل‌های مربوط به سری خاص
    series_df = df[df['Series Name'] == series_name]
    
    # دیکشنری برای ذخیره ویژگی‌های هر سمپل
    sample_features = {}

    # بررسی هر سمپل
    for index, row in series_df.iterrows():
        sample_name = row['Sample Name']
        features = []
        
        # بررسی هر ستون که مقدار داشته باشد (غیر خالی یا 'unknown')
        for col in series_df.columns:
            if pd.notna(row[col]) and row[col] != 'unknown':
                features.append(col)
        
        # اضافه کردن ویژگی‌های هر سمپل به دیکشنری
        sample_features[sample_name] = features

    return sample_features

# تابع برای فیلتر کردن سمپل‌ها بر اساس ویژگی انتخابی
def filter_samples_by_feature(df, series_name, feature):
    # فیلتر کردن سمپل‌های مربوط به سری خاص
    series_df = df[df['Series Name'] == series_name]
    
    # فیلتر کردن سمپل‌هایی که ویژگی انتخاب‌شده مقدار دارند (غیر خالی)
    filtered_samples = series_df[series_df[feature].notna()]
    
    return filtered_samples

# تابع برای استخراج مقادیر یونیک یک ویژگی
def get_unique_values(df, feature):
    return df[feature].unique()

# تابع برای ذخیره سمپل‌های انتخاب شده در اکسل
def save_selected_samples(df, file_name):
    df.to_excel(file_name, index=False)
    print(f"سمپل‌های فیلتر شده در فایل '{file_name}' ذخیره شدند.")

# دریافت ورودی کاربر برای نام سری
series_name = input("لطفاً نام سری مورد نظر خود را وارد کنید: ")

# بارگذاری فایل اکسل
file_path = "geo_samples_data.xlsx"
df = pd.read_excel(file_path)

# گرفتن همه سری‌های موجود
all_series = df['Series Name'].dropna().unique()

print("\nسری‌های موجود:")
for idx, s in enumerate(all_series, 1):
    print(f"{idx}. {s}")

# لیست نهایی برای ذخیره داده‌های فیلترشده
all_filtered_data = []

# پردازش تک‌تک سری‌ها
for series_name in all_series:

    print("\n" + "="*50)
    print(f"پردازش سری: {series_name}")

    # فیلتر داده‌های سری
    series_df = df[df['Series Name'] == series_name]

    # پیدا کردن ویژگی‌های دارای مقدار
    available_features = []

    for col in series_df.columns:

        # اگر حداقل یک مقدار معتبر داشته باشد
        valid_values = series_df[col].dropna()

        valid_values = valid_values[
            (valid_values != '') &
            (valid_values != 'unknown')
        ]

        if len(valid_values) > 0:
            available_features.append(col)

    # نمایش ویژگی‌ها
    print("\nویژگی‌های موجود:")
    for idx, feature in enumerate(available_features, 1):
        print(f"{idx}. {feature}")

    # انتخاب ویژگی
    try:
        selected_feature_idx = int(
            input(f"\nشماره ویژگی موردنظر برای {series_name}: ")
        ) - 1

        selected_feature = available_features[selected_feature_idx]

    except:
        print("انتخاب نامعتبر")
        continue

    print(f"\nویژگی انتخاب‌شده: {selected_feature}")

    # گرفتن مقادیر یونیک
    unique_values = series_df[selected_feature].dropna().unique()

    unique_values = [
        v for v in unique_values
        if str(v).strip() != '' and str(v).lower() != 'unknown'
    ]

    # نمایش مقادیر
    print("\nمقادیر موجود:")
    for idx, value in enumerate(unique_values, 1):
        print(f"{idx}. {value}")

    # انتخاب مقدار
    try:
        selected_value_idx = int(
            input("\nشماره مقدار موردنظر: ")
        ) - 1

        selected_value = unique_values[selected_value_idx]

    except:
        print("انتخاب نامعتبر")
        continue

    print(f"\nمقدار انتخاب‌شده: {selected_value}")

    # فیلتر نهایی
    filtered_df = series_df[
        series_df[selected_feature] == selected_value
    ]

    # اضافه به خروجی نهایی
    all_filtered_data.append(filtered_df)

# ترکیب همه داده‌های فیلترشده
if len(all_filtered_data) > 0:

    final_df = pd.concat(all_filtered_data, ignore_index=True)

    output_file = "multi_series_filtered_samples.xlsx"

    final_df.to_excel(output_file, index=False)

    print("\n" + "="*50)
    print(f"فایل نهایی ذخیره شد: {output_file}")

else:
    print("هیچ داده‌ای فیلتر نشد.")
"""
این کد یک **ابزار کامل برای جستجو، استخراج و فیلتر کردن داده‌های GEO (Gene Expression Omnibus)** از NCBI است. در ادامه شرح گام‌به‌گام عملکرد آن:
## 🔍 بخش اول: جستجوی سری‌های GEO بر اساس بیماری
1. **دریافت نام بیماری** از کاربر (مثلاً "diabetes")
2. **جستجو در پایگاه داده NCBI** و یافتن سری‌های مرتبط (GSE...)
3. **استخراج اطلاعات هر سری** شامل:
   - عنوان، ارگانیسم، نوع آزمایش، خلاصه، پلتفرم، نمونه‌ها (GSM)
4. **ذخیره در فایل اکسل** با نام `[بیماری]_geo_data.xlsx`
5. **فیلتر کردن داده‌ها** با انتخاب:
   - بیماری خاص
   - ارگانیسم (مثلاً انسان یا موش)
   - نوع بافت (skin یا blood)
## 🧬 بخش دوم: استخراج جزئیات نمونه‌ها (Samples)
1. **دریافت نام سری** از کاربر (مثل GSE12345)
2. **یافتن همه GSM‌ها** (نمونه‌ها) مربوط به آن سری
3. **استخراج اطلاعات کامل هر نمونه** شامل:
   - وضعیت، عنوان، نوع نمونه، منبع، ارگانیسم
   - نوع مولکول استخراج شده، پروتکل استخراج
   - استراتژی کتابخانه، مدل دستگاه
   - **ویژگی‌های بالینی** (Characteristics) مثل سن، جنسیت، بافت
4. **ذخیره در فایل** `geo_samples_data.xlsx`
## 🎯 بخش سوم: فیلتر پیشرفته نمونه‌ها
1. **بارگذاری** فایل نمونه‌ها
2. **دریافت نام سری** از کاربر
3. **نمایش تمام ویژگی‌های موجود** برای هر نمونه (مثلاً `Characteristics_age`، `Characteristics_tissue`)
4. **انتخاب یک ویژگی خاص** (مثلاً `Characteristics_disease_state`)
5. **نمایش مقادیر یونیک** آن ویژگی (مثلاً "control"، "patient")
6. **فیلتر نهایی** و ذخیره نمونه‌های انتخابی در `filtered_samples.xlsx`
## 📊 خروجی نهایی
- فایل اکسل حاوی **نمونه‌های فیلتر شده** بر اساس بیماری، بافت و ویژگی بالینی خاص
- مناسب برای **تحلیل‌های بیوانفورماتیکی** بعدی مثل Differential Expression
## ⚠️ نکات مهم
- کد فقط **صفحه اول** نتایج جستجو را می‌گیرد (برای سری‌های بیشتر نیاز به Pagination دارد)
- از **BeautifulSoup** برای پارسینگ HTML استفاده می‌کند (نیاز به به‌روزرسانی در صورت تغییر ساختار NCBI)
- برای استفاده عملی، بهتر است از **API رسمی NCBI (Entrez)** استفاده شود
## مثال کاربردی
اگر کاربر بیماری "breast cancer" را جستجو کند:
1. پیدا کردن همه سری‌های مربوط به سرطان پستان
2. انتخاب سری GSE12345 و ارگانیسم "Homo sapiens"
3. فیلتر بر اساس بافت "blood"
4. انتخاب ویژگی "Characteristics_subtype" با مقدار "Luminal A"
5. خروجی: اکسل شامل همه نمونه‌های Luminal A از خون بیماران سرطانی
"""