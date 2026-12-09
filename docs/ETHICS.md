# Ethical Data Analysis

## Privacy

The dataset contains public education statistics collected from the World Bank. No individual student names, personal information or personal identifiers are collected.

Privacy schema validation passed successfully.

## Bias Analysis

The dataset contains 3,528 records across 195 countries from 2000 to 2024.

- Primary completion data missing: 6.43%
- Lower secondary completion data missing: 14.37%
- Minimum country reporting coverage: 1 year
- Maximum country reporting coverage: 25 years
- Average reporting coverage: 18.09 years

These results show that some countries have more available information than others, which can affect the accuracy and fairness of comparisons.

## Bias Mitigation

Missing values are preserved instead of being replaced with zeros. Gender comparisons only use records containing both male and female completion rates.

- Matched primary education records: 3,238
- Matched lower secondary education records: 2,963

Completion rates above 100% are preserved because the World Bank indicator uses a gross completion proxy.

## Limitations

The dataset does not represent every country or student equally. Missing information and differences in reporting coverage should be considered when interpreting the results.