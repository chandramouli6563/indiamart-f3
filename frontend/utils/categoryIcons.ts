// Category Icon Mapping
// Maps category names to unique Ionicons

export const categoryIconMap: { [key: string]: string } = {
  // Electronics & Technology
  'electronics': 'flash',
  'mobile phones': 'phone-portrait',
  'computers': 'laptop',
  'tablets': 'tablet-portrait',
  'cameras': 'camera',
  'audio': 'headset',
  'gaming': 'game-controller',
  'smart watches': 'watch',
  'televisions': 'tv',
  'home appliances': 'home',
  
  // Fashion & Apparel
  'fashion': 'shirt',
  'clothing': 'shirt',
  'footwear': 'footsteps',
  'accessories': 'glasses',
  'jewelry': 'diamond',
  'watches': 'time',
  'bags': 'bag-handle',
  'men': 'male',
  'women': 'female',
  'kids': 'happy',
  
  // Home & Living
  'home & kitchen': 'home',
  'furniture': 'bed',
  'home decor': 'flower',
  'kitchen': 'restaurant',
  'appliances': 'bulb',
  'bedding': 'bed',
  'storage': 'file-tray-full',
  
  // Beauty & Personal Care
  'beauty': 'sparkles',
  'cosmetics': 'color-palette',
  'skincare': 'water',
  'haircare': 'cut',
  'fragrances': 'rose',
  'personal care': 'heart',
  
  // Grocery & Food
  'grocery': 'cart',
  'food': 'fast-food',
  'beverages': 'wine',
  'snacks': 'pizza',
  'organic': 'leaf',
  
  // Sports & Fitness
  'sports': 'basketball',
  'fitness': 'barbell',
  'outdoor': 'sunny',
  'cycling': 'bicycle',
  'gym': 'fitness',
  
  // Automotive
  'automotive': 'car',
  'car accessories': 'car-sport',
  'bike accessories': 'bicycle',
  'tools': 'construct',
  
  // Industrial & Business
  'industrial': 'business',
  'machinery': 'cog',
  'tools & equipment': 'hammer',
  'safety equipment': 'shield-checkmark',
  'office supplies': 'briefcase',
  
  // Books & Media
  'books': 'book',
  'stationery': 'pencil',
  'magazines': 'newspaper',
  'music': 'musical-notes',
  'movies': 'film',
  
  // Toys & Kids
  'toys': 'game-controller',
  'baby products': 'balloon',
  'educational': 'school',
  
  // Health & Wellness
  'health': 'fitness',
  'medical': 'medical',
  'supplements': 'nutrition',
  'fitness equipment': 'barbell',
  
  // Others
  'gifts': 'gift',
  'pet supplies': 'paw',
  'gardening': 'leaf',
  'default': 'grid'
};

export const categoryColorMap: { [key: string]: string } = {
  'electronics': '#4A90E2',
  'mobile phones': '#5856D6',
  'computers': '#007AFF',
  'fashion': '#E94B3C',
  'clothing': '#FF2D55',
  'footwear': '#FF6B35',
  'home & kitchen': '#50C878',
  'furniture': '#34C759',
  'beauty': '#FF9500',
  'cosmetics': '#FF69B4',
  'grocery': '#32ADE6',
  'food': '#FFD700',
  'sports': '#8E44AD',
  'fitness': '#9B59B6',
  'automotive': '#1ABC9C',
  'industrial': '#95A5A6',
  'books': '#E67E22',
  'toys': '#F39C12',
  'health': '#27AE60',
  'default': '#666666'
};

/**
 * Get icon name for a category
 * @param categoryName - Name of the category
 * @returns Ionicon name
 */
export function getCategoryIcon(categoryName: string): string {
  const normalizedName = categoryName.toLowerCase().trim();
  return categoryIconMap[normalizedName] || categoryIconMap['default'];
}

/**
 * Get color for a category
 * @param categoryName - Name of the category
 * @returns Hex color code
 */
export function getCategoryColor(categoryName: string): string {
  const normalizedName = categoryName.toLowerCase().trim();
  return categoryColorMap[normalizedName] || categoryColorMap['default'];
}
