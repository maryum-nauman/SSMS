// foreign method, should be in Date: milliseconds elapsed since `date`.
export const msSince = (date) => new Date() - new Date(date);

// foreign method, should be in Date: hours elapsed since `date` (fractional).
export const hoursSince = (date) => msSince(date) / (1000 * 60 * 60);
