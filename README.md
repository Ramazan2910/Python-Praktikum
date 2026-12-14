# Satış məlumatlarının toplanması və ilkin emalı

Python praktikum üzrə bu sərbəst işin məqsədi üç mənbədən satış məlumatlarını birləşdirmək, səhv qeydləri təmizləmək və məhsullar üzrə regional satışları müqayisə etməkdir. Bütün məlumatlar **sintetikdir**. Generator eyni nəticəni almaq üçün sabit başlanğıc qiymətindən (`seed=2910`) istifadə edir.

## İcra qaydası

Layihənin əsas qovluğunda Python 3.12 ilə aşağıdakı əmrləri icra edin. İlk skript ilkin faylları yenidən yaradır. Hazır məlumatlarla işləmək üçün həmin addımı ötürə bilərsiniz.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/generate_data.py
python scripts/process_sales.py
python scripts/verify_results.py
```

Windows PowerShell-də mühiti aktivləşdirmək üçün `.venv\Scripts\Activate.ps1` əmrindən istifadə edin.

## Məlumatların quruluşu

`data/raw/` qovluğunda sales.csv, sales.xlsx və sales.json fayllarının hər birində 2 000 sətir var.

| Sütun | Mənası |
|---|---|
| sale_id | Satışın unikal kodu |
| sale_date | Satış tarixi (il-ay-gün) |
| product | Məhsulun adı |
| region | Satışın baş verdiyi şəhər və ya rayon |
| quantity | Satılan vahidlərin sayı |
| unit_price | Bir vahidin qiyməti (AZN) |

## Təmizləmə və nəticələr

Pandas üç faylı oxuyur və `concat()` ilə birləşdirir. Altı məcburi sütunun hər birində 3 boş xana var. Tarixlər və ədədlər vahid tipə çevrilir. `duplicated()` tam təkrarları müəyyən edir, `drop_duplicates()` isə ilk nüsxəni saxlayır.

6 000 sətirdən 16 tam təkrar (15 fayldaxili, 1 fayllararası) və daha 36 yararsız qeyd çıxarıldı. Sonuncu qrupa boş xanası, yanlış tarixi, müsbət tam ədəd olmayan miqdarı və ya sıfırdan böyük olmayan qiyməti olan satışlar daxildir. Qalan **5 948 satışın** kodları unikaldır. Hər satışın məbləği `revenue = quantity * unit_price` düsturu ilə hesablanır.

| Vahid qiymətinin göstəricisi | NumPy nəticəsi |
|---|---:|
| Ədədi orta | 8,716765 AZN |
| Median | 5,48 AZN |
| Standart kənarlaşma | 6,237257 AZN |
| Dispersiya | 38,903373 AZN² |

Orta qiymət hesablanarkən satılan miqdardan asılı olmayaraq hər satış qeydi eyni çəkiyə malikdir. Bütün təmizlənmiş məlumat toplusunu təsvir etdiyimiz üçün standart kənarlaşma və dispersiya hesablanarkən `ddof=0` seçilir. Kvadrat fərqlərin cəmi qeydlərin sayına bölünür.

## Çıxış faylları

- [CSV](data/processed/sales_clean.csv) və [Parquet](data/processed/sales_clean.parquet) fayllarında təmizlənmiş satışlar və hesablanmış məbləğlər saxlanılır.
- [Qiymət statistikası](reports/price_statistics.csv) dörd göstəricini tam dəqiqliklə təqdim edir.
- [Qruplaşdırılmış satışlar](reports/sales_by_product_region.csv) hər məhsul və region üzrə satış sayını, ümumi miqdarı və gəliri göstərir (`groupby`).
- [Yekun cədvəl](reports/revenue_pivot.csv) məhsulları sətirlərdə, regionları sütunlarda göstərir (`pivot_table`). Xanalarda ümumi gəlir, satış olmayan hallarda isə 0 yazılır.

Yoxlama skripti CSV və Parquet fayllarını yenidən oxudu. Sütunlar, sətir sayı və dəyərlər eynidir. Təmizlənmiş məlumatlarda, qruplaşdırılmış hesabatda və yekun cədvəldə ümumi gəlir **287 392,69 AZN** təşkil edir.
