import axios from 'axios';

const API_BASE_URL = 'http://localhost:8293/api';

// 创建axios实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    console.error('API Error:', error);
    return Promise.reject(error);
  }
);

// 类型定义
export interface Character {
  id: number;
  name: string;
  description?: string;
  style?: string;
  prompt?: string;
  status: string;
  frame_count: number;
  created_at: string;
  updated_at?: string;
}

export interface Sprite {
  id: number;
  character_id: number;
  action_type: string;
  frame_count: number;
  status: string;
  progress: number;
  created_at: string;
  updated_at?: string;
}

// 角色相关API
export const characterAPI = {
  // 获取角色列表
  getCharacters: async (): Promise<Character[]> => {
    const response = await api.get<Character[]>('/characters');
    return response as unknown as Character[];
  },
  
  // 获取单个角色
  getCharacter: async (id: number): Promise<Character> => {
    const response = await api.get<Character>(`/characters/${id}`);
    return response as unknown as Character;
  },
  
  // 创建角色
  createCharacter: async (data: Partial<Character>): Promise<Character> => {
    const response = await api.post<Character>('/characters', data);
    return response as unknown as Character;
  },
  
  // 更新角色
  updateCharacter: async (id: number, data: Partial<Character>): Promise<Character> => {
    const response = await api.put<Character>(`/characters/${id}`, data);
    return response as unknown as Character;
  },
  
  // 删除角色
  deleteCharacter: async (id: number): Promise<void> => {
    await api.delete(`/characters/${id}`);
  },
};

// 精灵图相关API
export const spriteAPI = {
  // 获取精灵图列表
  getSprites: async (characterId?: number): Promise<Sprite[]> => {
    const response = await api.get<Sprite[]>('/sprites', { params: { character_id: characterId } });
    return response as unknown as Sprite[];
  },
  
  // 获取单个精灵图
  getSprite: async (id: number): Promise<Sprite> => {
    const response = await api.get<Sprite>(`/sprites/${id}`);
    return response as unknown as Sprite;
  },
  
  // 创建精灵图
  createSprite: async (data: { character_id: number; action_type: string; frame_count: number }): Promise<Sprite> => {
    const response = await api.post<Sprite>('/sprites', data);
    return response as unknown as Sprite;
  },
  
  // 删除精灵图
  deleteSprite: async (id: number): Promise<void> => {
    await api.delete(`/sprites/${id}`);
  },
  
  // 重新生成精灵图
  regenerateSprite: async (id: number): Promise<void> => {
    await api.post(`/sprites/${id}/regenerate`);
  },
};

// 导出便捷方法
export const {
  getCharacters,
  getCharacter,
  createCharacter,
  updateCharacter,
  deleteCharacter,
} = characterAPI;

export const {
  getSprites,
  getSprite,
  createSprite,
  deleteSprite,
  regenerateSprite,
} = spriteAPI;

// 设置相关API
export const settingsAPI = {
  // 获取系统配置
  getConfig: async () => {
    const response = await api.get('/settings');
    return response.data;
  },
  
  // 更新火山引擎配置
  updateVolcengineConfig: async (config: any) => {
    const response = await api.post('/settings/volcengine', config);
    return response.data;
  },
  
  // 测试火山引擎配置
  testVolcengineConfig: async (config: any) => {
    const response = await api.post('/settings/volcengine/test', config);
    return response.data;
  },
  
  // 更新系统配置
  updateSystemConfig: async (config: any) => {
    const response = await api.post('/settings/system', config);
    return response.data;
  },
  
  // 获取火山引擎支持的模型
  getVolcengineModels: async () => {
    const response = await api.get('/settings/volcengine/models');
    return response.data;
  },
  
  // 检查火山引擎健康状态
  checkVolcengineHealth: async () => {
    const response = await api.get('/settings/health/volcengine');
    return response.data;
  },
};

export const {
  getConfig,
  updateVolcengineConfig,
  testVolcengineConfig,
  updateSystemConfig,
  getVolcengineModels,
  checkVolcengineHealth,
} = settingsAPI;
