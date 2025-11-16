const OrderPricingEngine = require("../src/orderPricingEngine");

describe("OrderPricingEngine", () => {
  let currencyConverterMock;

  beforeEach(() => {
    currencyConverterMock = {
      convert: jest.fn(async (amount, from, to) => amount)
    };
  });

  test("initializes with default values and allows property mutation", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    expect(engine.baseCurrency).toBe("USD");
    expect(engine.taxRate).toBe(0.2);
    expect(engine.discountRules.length).toBe(0);

    engine.setTaxRate(0.15);
    engine.changeBaseCurrency("EUR");
    expect(engine.taxRate).toBe(0.15);
    expect(engine.baseCurrency).toBe("EUR");
  });

  test("setTaxRate validates rate boundaries", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    expect(() => engine.setTaxRate(-0.1)).toThrow("Invalid tax rate");
    expect(() => engine.setTaxRate(1.1)).toThrow("Invalid tax rate");
    engine.setTaxRate(0.3);
    expect(engine.taxRate).toBe(0.3);
  });

  test("addDiscountRule and clearDiscountRules manage rules collection", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    const rule = { apply: jest.fn((amount) => amount - 10) };
    engine.addDiscountRule(rule);
    expect(engine.discountRules.length).toBe(1);

    engine.clearDiscountRules();
    expect(engine.discountRules.length).toBe(0);
  });

  test("addDiscountRule throws on invalid rule", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    expect(() => engine.addDiscountRule(null)).toThrow("Invalid discount rule");
    expect(() => engine.addDiscountRule({})).toThrow("Invalid discount rule");
  });

  test("changeBaseCurrency validates input", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    expect(() => engine.changeBaseCurrency("")).toThrow("Base currency is required");
    engine.changeBaseCurrency("GBP");
    expect(engine.baseCurrency).toBe("GBP");
  });

  test("calculateLineTotal computes correctly and validates input", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    const line = { quantity: 3, unitPrice: 100 };
    expect(engine.calculateLineTotal(line)).toBe(300);

    expect(() => engine.calculateLineTotal(null)).toThrow("Invalid line");
    expect(() => engine.calculateLineTotal({ quantity: "x", unitPrice: 10 })).toThrow("Invalid line");
    expect(() => engine.calculateLineTotal({ quantity: 1, unitPrice: "y" })).toThrow("Invalid line");
    expect(() => engine.calculateLineTotal({ quantity: -1, unitPrice: 10 })).toThrow("Negative values are not allowed");
    expect(() => engine.calculateLineTotal({ quantity: 1, unitPrice: -10 })).toThrow("Negative values are not allowed");
  });

  test("calculateOrderSubtotal sums line totals and validates input type", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    const lines = [
      { quantity: 1, unitPrice: 50 },
      { quantity: 2, unitPrice: 25 }
    ];
    expect(engine.calculateOrderSubtotal(lines)).toBe(100);

    expect(() => engine.calculateOrderSubtotal(null)).toThrow("Lines must be an array");
  });

  test("applyDiscounts applies rules sequentially and validates result", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    const rule1 = { apply: jest.fn((amount) => amount - 10) };
    const rule2 = { apply: jest.fn((amount) => amount * 0.9) };
    engine.addDiscountRule(rule1);
    engine.addDiscountRule(rule2);

    const result = engine.applyDiscounts(100, { vip: true });
    expect(result).toBe(81);
    expect(rule1.apply).toHaveBeenCalledWith(100, { vip: true });
    expect(rule2.apply).toHaveBeenCalledWith(90, { vip: true });
  });

  test("applyDiscounts throws when rule returns invalid value", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    const badRule = { apply: jest.fn(() => -5) };
    engine.addDiscountRule(badRule);
    expect(() => engine.applyDiscounts(100, {})).toThrow("Discount rule returned invalid value");
  });

  test("calculateTax computes tax and validates amount", () => {
    const engine = new OrderPricingEngine(currencyConverterMock);
    engine.setTaxRate(0.2);
    expect(engine.calculateTax(100)).toBe(20);
    expect(() => engine.calculateTax(-1)).toThrow("Amount cannot be negative");
  });

  test("calculateTotal integrates all steps and uses currency converter", async () => {
    const engine = new OrderPricingEngine(currencyConverterMock, "USD");
    const rule = { apply: jest.fn((amount) => amount - 10) };
    engine.setTaxRate(0.1);
    engine.addDiscountRule(rule);

    const lines = [
      { quantity: 2, unitPrice: 50 },
      { quantity: 1, unitPrice: 100 }
    ];

    const result = await engine.calculateTotal(lines, "EUR", { vip: true });

    expect(result.subtotal).toBe(200);
    expect(result.discounted).toBe(190);
    expect(result.tax).toBe(19);
    expect(result.total).toBe(209);
    expect(result.currency).toBe("EUR");
    expect(result.totalInCurrency).toBe(209);
    expect(currencyConverterMock.convert).toHaveBeenCalledWith(209, "USD", "EUR");
  });

  test("calculateTotal throws when converter returns invalid value", async () => {
    currencyConverterMock.convert = jest.fn(async () => -1);
    const engine = new OrderPricingEngine(currencyConverterMock);
    const lines = [{ quantity: 1, unitPrice: 10 }];

    await expect(engine.calculateTotal(lines, "USD", {})).rejects.toThrow("Conversion returned invalid value");
  });
});