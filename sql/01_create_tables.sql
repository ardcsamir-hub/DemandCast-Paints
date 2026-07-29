CREATE TABLE DimProduct (
    ProductId VARCHAR(20) PRIMARY KEY,
    ProductFamily VARCHAR(100) NOT NULL
);

CREATE TABLE DimRegion (
    RegionId INT IDENTITY(1,1) PRIMARY KEY,
    RegionName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE DimChannel (
    ChannelId INT IDENTITY(1,1) PRIMARY KEY,
    ChannelName VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE FactDemandForecast (
    ForecastDate DATE NOT NULL,
    YearWeek VARCHAR(10) NOT NULL,
    ProductId VARCHAR(20) NOT NULL,
    RegionName VARCHAR(50) NOT NULL,
    ChannelName VARCHAR(50) NOT NULL,
    DemandQty DECIMAL(18,2),
    BaselineForecastQty DECIMAL(18,2),
    ForecastDemandQty DECIMAL(18,2),
    AbsoluteErrorQty DECIMAL(18,2),
    CurrentStockQty DECIMAL(18,2),
    InboundQty DECIMAL(18,2),
    ProjectedStockQty DECIMAL(18,2),
    CoverageWeeks DECIMAL(18,4),
    PotentialShortageQty DECIMAL(18,2),
    StockoutRisk VARCHAR(20)
);

CREATE TABLE FactModelMetric (
    ExecutionDate DATETIME2 DEFAULT SYSDATETIME(),
    ModelName VARCHAR(100) NOT NULL,
    MAE DECIMAL(18,6),
    RMSE DECIMAL(18,6),
    WAPE DECIMAL(18,6),
    Bias DECIMAL(18,6),
    R2 DECIMAL(18,6)
);