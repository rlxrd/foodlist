import { Link } from 'react-router-dom';
import type { Dish } from '../types';

interface DishCardProps {
  dish: Dish;
}

export function DishCard({ dish }: DishCardProps) {
  const imageUrl = dish.image_path
    ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${dish.image_path}`
    : 'https://via.placeholder.com/300x200?text=No+Image';

  return (
    <Link
      to={`/dishes/${dish.id}`}
      className="block bg-white rounded-lg shadow-md overflow-hidden hover:shadow-lg transition-shadow"
    >
      <div className="aspect-video w-full overflow-hidden bg-gray-200">
        <img
          src={imageUrl}
          alt={dish.name}
          className="w-full h-full object-cover"
          onError={(e) => {
            e.currentTarget.src = 'https://via.placeholder.com/300x200?text=No+Image';
          }}
        />
      </div>
      <div className="p-4">
        <h3 className="text-lg font-semibold text-gray-900 mb-2">{dish.name}</h3>
        {dish.description && (
          <p className="text-sm text-gray-600 mb-3 line-clamp-2">
            {dish.description}
          </p>
        )}
        <div className="flex items-center justify-between">
          {dish.calories !== null && (
            <span className="text-sm font-medium text-orange-600">
              {dish.calories} ккал
            </span>
          )}
          {dish.tags.length > 0 && (
            <div className="flex gap-1 flex-wrap">
              {dish.tags.slice(0, 2).map((tag) => (
                <span
                  key={tag.id}
                  className="px-2 py-1 text-xs bg-blue-100 text-blue-700 rounded"
                >
                  {tag.name}
                </span>
              ))}
              {dish.tags.length > 2 && (
                <span className="px-2 py-1 text-xs bg-gray-100 text-gray-600 rounded">
                  +{dish.tags.length - 2}
                </span>
              )}
            </div>
          )}
        </div>
      </div>
    </Link>
  );
}
