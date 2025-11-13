import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { dishesApi } from '../api/dishes';
import { DishCard } from '../components/DishCard';
import { DishFilters } from '../components/DishFilters';
import { Pagination } from '../components/Pagination';

export function HomePage() {
  const [page, setPage] = useState(1);
  const [selectedTags, setSelectedTags] = useState<string[]>([]);
  const [searchQuery, setSearchQuery] = useState('');

  const { data, isLoading, error } = useQuery({
    queryKey: ['dishes', page, selectedTags, searchQuery],
    queryFn: () =>
      dishesApi.getDishes({
        page,
        limit: 12,
        tags: selectedTags.join(','),
        search: searchQuery || undefined,
      }),
  });

  const handleTagsChange = (tags: string[]) => {
    setSelectedTags(tags);
    setPage(1);
  };

  const handleSearchChange = (search: string) => {
    setSearchQuery(search);
    setPage(1);
  };

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-6">Блюда</h1>

      <DishFilters
        selectedTags={selectedTags}
        searchQuery={searchQuery}
        onTagsChange={handleTagsChange}
        onSearchChange={handleSearchChange}
      />

      {isLoading && (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
        </div>
      )}

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded">
          Ошибка загрузки блюд
        </div>
      )}

      {data && (
        <>
          {data.items.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-500 text-lg">Блюда не найдены</p>
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">
                {data.items.map((dish) => (
                  <DishCard key={dish.id} dish={dish} />
                ))}
              </div>

              <Pagination
                currentPage={page}
                totalPages={data.pages}
                onPageChange={setPage}
              />
            </>
          )}
        </>
      )}
    </div>
  );
}
