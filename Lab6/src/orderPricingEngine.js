class OrderPricingEngine {
  constructor(currencyConverter, baseCurrency = "USD") {
    this.currencyConverter = currencyConverter;
    this.baseCurrency = baseCurrency;
    this.taxRate = 0.2;
    this.discountRules = [];
  }

  setTaxRate(rate) {
    if (rate < 0 || rate > 1) {
      throw new Error("Invalid tax rate");
    }
    this.taxRate = rate;
  }

  addDiscountRule(rule) {
    if (!rule || typeof rule.apply !== "function") {
      throw new Error("Invalid discount rule");
    }
    this.discountRules.push(rule);
  }

  clearDiscountRules() {
    this.discountRules = [];
  }

  changeBaseCurrency(newCurrency) {
    if (!newCurrency) {
      throw new Error("Base currency is required");
    }
    this.baseCurrency = newCurrency;
  }

  calculateLineTotal(line) {
    if (!line || typeof line.quantity !== "number" || typeof line.unitPrice !== "number") {
      throw new Error("Invalid line");
    }
    if (line.quantity < 0 || line.unitPrice < 0) {
      throw new Error("Negative values are not allowed");
    }
    return line.quantity * line.unitPrice;
  }

  calculateOrderSubtotal(lines) {
    if (!Array.isArray(lines)) {
      throw new Error("Lines must be an array");
    }
    return lines.reduce((sum, line) => sum + this.calculateLineTotal(line), 0);
  }

  applyDiscounts(subtotal, context) {
    return this.discountRules.reduce((current, rule) => {
      const result = rule.apply(current, context);
      if (typeof result !== "number" || result < 0) {
        throw new Error("Discount rule returned invalid value");
      }
      return result;
    }, subtotal);
  }

  calculateTax(amount) {
    if (amount < 0) {
      throw new Error("Amount cannot be negative");
    }
    return amount * this.taxRate;
  }

  async calculateTotal(lines, currency = this.baseCurrency, context = {}) {
    const subtotalBase = this.calculateOrderSubtotal(lines);
    const discountedBase = this.applyDiscounts(subtotalBase, context);
    const taxBase = this.calculateTax(discountedBase);
    const totalBase = discountedBase + taxBase;
    const converted = await this.currencyConverter.convert(totalBase, this.baseCurrency, currency);
    if (typeof converted !== "number" || converted < 0) {
      throw new Error("Conversion returned invalid value");
    }
    return {
      subtotal: subtotalBase,
      discounted: discountedBase,
      tax: taxBase,
      total: totalBase,
      currency,
      totalInCurrency: converted
    };
  }
}

module.exports = OrderPricingEngine;