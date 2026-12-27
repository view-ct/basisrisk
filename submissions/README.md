# Add your index to the results table
One folder `submissions/NAME/` with two files, then run `python code/results_table.py` (results in results/results_table.*).

`index.csv`, one value per province and year (made-up numbers):

    province,year,value
    Loei,1982,12.5
    Loei,1983,8.0

`about.json`, exactly these six keys (made-up example):

    {"name": "Example index", "bad": "low", "source": "who made the data, with a link",
     "licence": "its licence", "window": "September-October", "tries": 3}

- Provinces: Loei, Sakon Nakhon, Yasothon, Si Sa Ket, Surin, Buri Ram, Maha Sarakham, Kalasin, Khon Kaen. All nine are needed.
- Years: 1982 to 2024 without 1994, all 42 for every province, and no others.
- `bad`: say whether "low" or "high" values are bad.
- `tries`: count every version you tried (window, threshold, data source, trend correction, first year, direction). An index whose weights or model were fitted to the losses of these provinces cannot be judged here, whatever number is stated; say so in `source`.
- These nine provinces are seen data: a good row proves nothing. Provinces kept back are not accepted.
- A row is a claim by its sender: the maintainers check only the format and the calculation, not the index values or the number of tries.

## เพิ่มดัชนีของคุณในตารางผล
สร้างโฟลเดอร์ `submissions/ชื่อ/` ที่มีสองไฟล์ข้างบน แล้วสั่ง `python code/results_table.py`

- `index.csv` มีหัวตาราง `province,year,value` หนึ่งค่าต่อจังหวัดต่อปี ใช้ชื่อจังหวัดภาษาอังกฤษตามรายการข้างบน ครบทั้งเก้าจังหวัด
- ปี ค.ศ. 1982 ถึง 2024 เว้น 1994 ครบ 42 ปีทุกจังหวัด ไม่รับปีอื่น
- `about.json` มีหกช่องตามตัวอย่างเท่านั้น บอกที่มา ใบอนุญาต ช่วงเดือน และว่าค่าต่ำ (`low`) หรือค่าสูง (`high`) คือปีที่แย่
- `tries` ต้องนับทุกแบบที่เคยลอง (ช่วงเวลา เกณฑ์ แหล่งข้อมูล การตัดแนวโน้ม ปีเริ่มต้น ทิศทาง) ดัชนีที่ปรับน้ำหนักหรือสร้างแบบจำลองจากความเสียหายของจังหวัดเหล่านี้ ตัดสินที่นี่ไม่ได้ ไม่ว่าจะระบุจำนวนเท่าไร ให้บอกไว้ใน `source`
- ข้อมูลเก้าจังหวัดนี้ถูกดูมาแล้ว ได้คะแนนดีก็ยังไม่พิสูจน์อะไร จังหวัดที่กันไว้ทดสอบไม่รับ
- แต่ละแถวเป็นคำกล่าวอ้างของผู้ส่ง ผู้ดูแลตรวจแค่รูปแบบไฟล์และการคำนวณ ไม่ได้ตรวจค่าดัชนีหรือจำนวนครั้งที่ลอง
