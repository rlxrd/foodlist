import { apiClient } from './client';
import type { Tag } from '../types';

export const tagsApi = {
  getTags: async (): Promise<Tag[]> => {
    const response = await apiClient.get<Tag[]>('/api/tags');
    return response.data;
  },

  createTag: async (name: string): Promise<Tag> => {
    const response = await apiClient.post<Tag>('/api/tags', { name });
    return response.data;
  },
};
