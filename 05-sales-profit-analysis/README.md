# Sales & Profit Analysis (Excel, Tableau & Python/Colab)

**Tools:** Excel, Tableau, Python / Google Colab  
**Video presentation:** [https://youtu.be/V63SkVHVRC8](https://youtu.be/V63SkVHVRC8)

Sales and profitability analysis combining spreadsheet/Tableau presentation work with two Colab notebooks.

## Notebooks

### Superstore sales and profitability

[`notebooks/Superstore_Sales_and_Profitability_Analysis.ipynb`](notebooks/Superstore_Sales_and_Profitability_Analysis.ipynb)

- Sample Superstore extract with **9,994** rows and 20 columns
- Profit by **region** and **segment**: Consumer led in the West, East, and South; Corporate led in the Central region
- Sub-category profit ranking
- Recommendation in the notebook: discontinue loss-making sub-categories **Supplies, Bookcases, and Tables**, and focus on higher-profit **Copiers, Phones, and Accessories**
- Broader takeaways: lean into stronger region/segment combinations, avoid discounts that erase margin, and invest in profitable sub-categories

### Fancy Fruits profitability

[`notebooks/Fancy_Fruits_Profitability_Analysis.ipynb`](notebooks/Fancy_Fruits_Profitability_Analysis.ipynb)

- 81 complete product rows; profit = sales price per pound − cost per pound
- Profit-margin analysis averaging **~38%** (notebook mean **37.95%**, median **38.14%**)
- Histogram range about **33% to 42%**
- Recommendations: renegotiate cost on low-margin items such as FRT-APO, consider price tests on steady low-margin demand, and promote or bundle higher-margin items such as FRT-JAU

The source CSVs / Excel files used in Colab are not stored in this repository. The notebooks still show the cleaning steps, calculations, charts, and written recommendations.
