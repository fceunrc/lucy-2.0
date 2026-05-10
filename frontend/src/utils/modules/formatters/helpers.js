// By Carlos Dagorret (c) - 2026
export function findByValue(items, value) {
  return items.find((item) => item.value === value);
}

export function debounce(fn, wait) {
  let timer = null;

  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), wait);
  };
}
