import { apiClient } from './client';
import type { Dish, DishListResponse } from '../types';

export interface GetDishesParams {
  page?: number;
  limit?: number;
  tags?: string;
  search?: string;
}

export const dishesApi = {
  getDishes: async (params: GetDishesParams = {}): Promise<DishListResponse> => {
    const response = await apiClient.get<DishListResponse>('/api/dishes', { params });
    return response.data;
  },

  getDish: async (id: number): Promise<Dish> => {
    const response = await apiClient.get<Dish>(`/api/dishes/${id}`);
    return response.data;
  },

  createDish: async (data: FormData): Promise<Dish> => {
    const response = await apiClient.post<Dish>('/api/dishes', data, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  updateDish: async (id: number, data: FormData): Promise<Dish> => {
    const response = await apiClient.put<Dish>(`/api/dishes/${id}`, data, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  deleteDish: async (id: number): Promise<void> => {
    await apiClient.delete(`/api/dishes/${id}`);
  },
};
