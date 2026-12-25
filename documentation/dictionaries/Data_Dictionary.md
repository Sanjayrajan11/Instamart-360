# Data dictionary

Tables in the Power BI model. Hidden columns support sorting, joins and calculations.

## DimCompany

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Company Key | int64 | no |
| Company | string | yes |
| Brand | string | yes |
| Order Value Basis | string | yes |
| Basis Note | string | yes |
| Colour | string | no |
| Brand Order | int64 | no |

## DimQuarter

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Quarter Key | int64 | no |
| Quarter | string | yes |
| Fiscal Year | string | yes |
| Quarter No | int64 | no |
| Quarter End | dateTime | yes |
| Days | int64 | no |
| Quarter Index | int64 | no |

## DimMetric

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Metric Key | int64 | no |
| Metric | string | yes |
| Metric Name | string | yes |
| Unit | string | yes |
| Definition | string | yes |
| Aggregation | string | no |

## DimSource

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Source ID | string | yes |
| Publisher | string | yes |
| Title | string | yes |
| Source Type | string | yes |
| Published | string | yes |
| URL | string | yes |
| Authority | string | yes |

## DimCity

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| City | string | yes |
| State | string | yes |
| Latitude | double | no |
| Longitude | double | no |
| Urban Population 2011 | int64 | yes |
| Population Growth % | double | yes |
| Density per sq km | double | yes |
| Area Basis | string | yes |
| Internet Households % | double | yes |
| Car Households % | double | yes |
| Urban Households % | double | yes |
| State Income per Person | double | yes |
| Weather City | int64 | no |

## FactCompanyQuarterly

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Company Key | int64 | no |
| Quarter Key | int64 | no |
| Metric Key | int64 | no |
| Value | double | no |
| Classification | string | yes |
| Source IDs | string | yes |

## FactCostBenchmark

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Benchmark ID | int64 | no |
| Benchmark | string | yes |
| Point Estimate | double | no |
| Low | double | no |
| High | double | no |
| Unit | string | yes |
| Basis | string | yes |
| Source ID | string | yes |
| Evidence Type | string | yes |

## FactMetricAudit

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Company Key | int64 | no |
| Quarter Key | int64 | no |
| Metric Key | int64 | no |
| Dataset Value | double | no |
| Check Value | double | no |
| Check Method | string | yes |
| Audit Status | string | yes |
| Page | string | yes |
| Document URL | string | yes |

## FactHoliday

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Date | dateTime | yes |
| Holiday | string | yes |
| Day | string | yes |
| Authority | string | yes |

## WeatherHistory

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| City | string | no |
| Observed At | string | no |
| Temperature C | double | no |
| Rain mm | double | no |
| Fetched At | string | no |

## PipelineRun

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Run ID | string | yes |
| Started | dateTime | yes |
| Seconds | double | no |
| Run Status | string | yes |
| Host | string | yes |
| Database | string | yes |
| Rows Written | int64 | no |
| Failed Steps | int64 | no |
| Skipped Steps | int64 | no |

## PipelineStep

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Run ID | string | no |
| Step No | int64 | yes |
| Step | string | yes |
| Step Status | string | yes |
| Seconds | double | no |
| Rows Written | int64 | no |
| Attempts | int64 | no |
| Message | string | yes |

## DataQuality

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Run ID | string | no |
| Check ID | string | yes |
| Dimension | string | yes |
| Check | string | yes |
| Records Checked | int64 | no |
| Exceptions Found | int64 | no |
| Check Status | string | yes |

## ScenarioPreset

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Scenario | string | yes |
| Scenario Order | int64 | no |
| Basket Change | double | no |
| Delivery Change Pct | double | no |
| Orders Fixed | double | no |
| Orders Factor | double | no |
| Scenario Note | string | yes |

## BridgeStep

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Step | string | yes |
| Step Order | int64 | no |

## CostComponent

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Component | string | yes |
| Component Order | int64 | no |
| Behaviour | string | yes |
| Zone | string | yes |
| Evidence | string | yes |
| Scene Key | string | no |
| Short name | string | yes |

## Cost Choice

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Cost view | string | yes |
| Cost Order | int64 | no |
| Cost Key | string | no |

## UnitBridge

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Line | string | yes |
| Line Order | int64 | no |

## EbitdaBridge

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Driver | string | yes |
| Driver Order | int64 | no |

## GrowthMode

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Growth View | string | yes |
| Growth Order | int64 | no |

## BenchmarkRow

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Measure | string | yes |
| Measure Order | int64 | no |
| Row Key | string | no |

## Store View

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Camera | string | yes |
| Camera Order | int64 | no |
| Camera Key | string | no |

## City Zone

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| City part | string | yes |
| Part Order | int64 | no |
| Part Key | string | no |

## City Scope

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Cities shown | string | yes |
| Scope Order | int64 | no |
| Top N | int64 | no |

## Audit Class

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Audit class | string | yes |
| Class Order | int64 | no |
| Class Code | string | no |

## City Label

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| City Name | string | no |
| Dx | double | no |
| Dy | double | no |
| Anchor | string | no |

## Indicator

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Indicator | string | yes |
| Indicator Order | int64 | no |

## Weather Pick

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Weather city | string | yes |

## Compare 1

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| First comparison | string | yes |

## Compare 2

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Second comparison | string | yes |

## Time Range

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Time range | string | yes |
| Range Order | int64 | no |
| From Day | double | no |
| To Day | double | no |

## Pipeline Stage

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Stage | string | yes |
| Stage Order | int64 | no |
| Stage Key | string | no |

## Stage Line

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Line Stage | int64 | no |
| Line | int64 | no |
| Detail | string | yes |
| Line Key | int64 | no |

## Insight

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Page | string | no |
| Slot | int64 | no |
| Type | string | yes |
| Kind | string | no |
| Key | string | no |

## LiveCurrent

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| City | string | yes |
| Observed At | dateTime | yes |
| Temperature C | double | no |
| Feels Like C | double | no |
| Humidity Pct | double | no |
| Rain Now mm | double | no |
| Weather Code | int64 | no |
| Wind kmh | double | no |
| Fetched At | dateTime | no |

## LiveHourly

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| City | string | no |
| Hour | dateTime | yes |
| Date | dateTime | no |
| Temperature C | double | no |
| Rain mm | double | no |
| Humidity Pct | double | no |
| Wind kmh | double | no |
| Period | string | yes |

## QuarterPick

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Reporting quarter | string | yes |
| Pick Index | int64 | no |
| Pick Order | int64 | no |

## Scene Image

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Scene | string | no |
| Part | int64 | no |
| Chunk | string | no |

## City Focus

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Choose a city | string | yes |

## RefreshInfo

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Refreshed At | dateTime | no |

## DimDate

Loaded by: Power Query

| Column | Type | Visible |
|---|---|---|
| Date | dateTime | yes |
| Year | int64 | yes |
| Month | string | yes |
| Month No | int64 | no |
| Weekday | string | yes |

## Set Basket

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Basket value (₹) | double | yes |

## Set Orders

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Daily orders | double | yes |

## Set Delivery

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Delivery cost (₹) | double | yes |

## Set Area

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Store area (sq ft) | double | yes |

## Set Rent

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Rent (₹ per sq ft) | double | yes |

## Set Staff

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Employees | double | yes |

## Set Salary

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Salary (₹ a month) | double | yes |

## Set Realisation

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Realisation rate (%) | double | yes |

## Set Packaging

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Packaging and support (₹) | double | yes |

## Set Supply

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Supply chain (₹) | double | yes |

## Set Wastage

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Extra wastage (% basket) | double | yes |

## Set Utilities

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Utilities (₹ per sq ft) | double | yes |

## Weight Size

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Market size | double | yes |

## Weight Growth

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Population growth | double | yes |

## Weight Density

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Density | double | yes |

## Weight Digital

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Internet homes | double | yes |

## Weight Income

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| State income | double | yes |

## Axis Orders

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Orders a day | double | yes |

## Grid Basket

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Basket | double | yes |

## Grid Delivery

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Delivery | double | yes |

## Explore

Loaded by: DAX calculated table

| Column | Type | Visible |
|---|---|---|
| Explore Metric | string | yes |
| Explore Fields | string | no |
| Explore Order | int64 | no |

## Period View

Loaded by: Calculation group

| Column | Type | Visible |
|---|---|---|
| View | string | yes |
| View Order | int64 | no |

## Relationships

| From (many) | To (one) |
|---|---|
| FactCompanyQuarterly[Company Key] | DimCompany[Company Key] |
| FactCompanyQuarterly[Quarter Key] | DimQuarter[Quarter Key] |
| FactCompanyQuarterly[Metric Key] | DimMetric[Metric Key] |
| FactMetricAudit[Company Key] | DimCompany[Company Key] |
| FactMetricAudit[Quarter Key] | DimQuarter[Quarter Key] |
| FactMetricAudit[Metric Key] | DimMetric[Metric Key] |
| LiveCurrent[City] | DimCity[City] |
| LiveHourly[City] | DimCity[City] |
| LiveHourly[Date] | DimDate[Date] |
| FactHoliday[Date] | DimDate[Date] |
| WeatherHistory[City] | DimCity[City] |
| PipelineStep[Run ID] | PipelineRun[Run ID] |
| DataQuality[Run ID] | PipelineRun[Run ID] |
