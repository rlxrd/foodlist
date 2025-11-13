import { useParams, Link, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { dishesApi } from '../api/dishes';
import { useAuthStore } from '../store/authStore';

export function DishDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const queryClient = useQueryClient();
  const { user } = useAuthStore();

  const { data: dish, isLoading, error } = useQuery({
    queryKey: ['dish', id],
    queryFn: () => dishesApi.getDish(Number(id)),
    enabled: !!id,
  });

  const deleteMutation = useMutation({
    mutationFn: () => dishesApi.deleteDish(Number(id)),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['dishes'] });
      navigate('/');
    },
  });

  const handleDelete = () => {
    if (window.confirm('Вы уверены, что хотите удалить это блюдо?')) {
      deleteMutation.mutate();
    }
  };

  if (isLoading) {
    return (
      <div className="flex justify-center items-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error || !dish) {
    return (
      <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
        Блюдо не найдено
      </div>
    );
  }

  const imageUrl = dish.image_path
    ? `${import.meta.env.VITE_API_URL || 'http://localhost:8000'}${dish.image_path}`
    : 'https://via.placeholder.com/600x400?text=No+Image';

  return (
    <div>
      <div className="mb-6">
        <Link to="/" className="text-blue-600 hover:text-blue-800">
          ← Назад к списку
        </Link>
      </div>

      <div className="bg-white rounded-lg shadow-md overflow-hidden">
        <div className="aspect-video w-full overflow-hidden bg-gray-200">
          <img
            src={imageUrl}
            alt={dish.name}
            className="w-full h-full object-cover"
            onError={(e) => {
              e.currentTarget.src = 'https://via.placeholder.com/600x400?text=No+Image';
            }}
          />
        </div>

        <div className="p-6">
          <div className="flex justify-between items-start mb-4">
            <h1 className="text-3xl font-bold text-gray-900">{dish.name}</h1>
            {user?.is_admin && (
              <div className="flex gap-2">
                <Link
                  to={`/dishes/${dish.id}/edit`}
                  className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700"
                >
                  Редактировать
                </Link>
                <button
                  onClick={handleDelete}
                  disabled={deleteMutation.isPending}
                  className="px-4 py-2 bg-red-600 text-white rounded-md hover:bg-red-700 disabled:opacity-50"
                >
                  Удалить
                </button>
              </div>
            )}
          </div>

          {dish.calories !== null && (
            <div className="mb-4">
              <span className="text-lg font-semibold text-orange-600">
                {dish.calories} ккал
              </span>
            </div>
          )}

          {dish.tags.length > 0 && (
            <div className="mb-6">
              <h2 className="text-sm font-medium text-gray-700 mb-2">Теги:</h2>
              <div className="flex flex-wrap gap-2">
                {dish.tags.map((tag) => (
                  <span
                    key={tag.id}
                    className="px-3 py-1 bg-blue-100 text-blue-700 rounded-full text-sm font-medium"
                  >
                    {tag.name}
                  </span>
                ))}
              </div>
            </div>
          )}

          {dish.description && (
            <div>
              <h2 className="text-lg font-semibold text-gray-900 mb-2">Описание:</h2>
              <p className="text-gray-700 whitespace-pre-wrap">{dish.description}</p>
            </div>
          )}

          <div className="mt-6 text-sm text-gray-500">
            Добавлено: {new Date(dish.created_at).toLocaleDateString('ru-RU')}
          </div>
        </div>
      </div>
    </div>
  );
}
