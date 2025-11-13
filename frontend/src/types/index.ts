export interface Tag {
  id: number;
  name: string;
}

export interface Dish {
  id: number;
  name: string;
  description: string | null;
  calories: number | null;
  image_path: string | null;
  created_at: string;
  tags: Tag[];
}

export interface DishListResponse {
  items: Dish[];
  total: number;
  page: number;
  pages: number;
}

export interface User {
  id: number;
  username: string;
  is_admin: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface LoginRequest {
  username: string;
  password: string;
}

export interface RegisterRequest {
  username: string;
  password: string;
}

export interface CreateDishRequest {
  name: string;
  description?: string;
  calories?: number;
  tag_ids: number[];
  image?: File;
}
