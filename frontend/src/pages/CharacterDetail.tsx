import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  Card, 
  Button, 
  Space, 
  Tag, 
  Descriptions, 
  List, 
  Progress,
  message,
  Spin
} from 'antd';
import { ArrowLeftOutlined, PlusOutlined, ReloadOutlined } from '@ant-design/icons';
import { getCharacter, getSprites, createSprite, Character, Sprite } from '../services/api';

const CharacterDetail: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const [character, setCharacter] = useState<Character | null>(null);
  const [sprites, setSprites] = useState<Sprite[]>([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (id) {
      loadCharacter(parseInt(id));
      loadSprites(parseInt(id));
    }
  }, [id]);

  const loadCharacter = async (characterId: number) => {
    try {
      const data = await getCharacter(characterId);
      setCharacter(data);
    } catch (error) {
      message.error('加载角色信息失败');
      navigate('/');
    }
  };

  const loadSprites = async (characterId: number) => {
    try {
      const data = await getSprites(characterId);
      setSprites(data);
    } catch (error) {
      message.error('加载精灵图列表失败');
    }
  };

  const handleCreateSprite = async (actionType: string, frameCount: number) => {
    if (!character) return;
    
    try {
      setLoading(true);
      await createSprite({
        character_id: character.id,
        action_type: actionType,
        frame_count: frameCount
      });
      message.success('精灵图生成任务已启动');
      loadSprites(character.id);
    } catch (error) {
      message.error('启动生成任务失败');
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status: string) => {
    const statusMap: Record<string, string> = {
      pending: 'orange',
      processing: 'blue',
      completed: 'green',
      failed: 'red',
    };
    return statusMap[status] || 'default';
  };

  const getStatusText = (status: string) => {
    const statusMap: Record<string, string> = {
      pending: '待处理',
      processing: '处理中',
      completed: '已完成',
      failed: '失败',
    };
    return statusMap[status] || status;
  };

  const actionTypes = [
    { value: 'idle', label: '待机', frames: 8 },
    { value: 'walk', label: '走路', frames: 10 },
    { value: 'run', label: '跑步', frames: 12 },
    { value: 'jump', label: '跳跃', frames: 8 },
    { value: 'attack', label: '攻击', frames: 6 },
    { value: 'defend', label: '防御', frames: 4 },
    { value: 'cast', label: '施法', frames: 8 },
    { value: 'death', label: '死亡', frames: 6 },
  ];

  if (!character) {
    return <Spin size="large" />;
  }

  return (
    <div>
      <Card 
        title={
          <Space>
            <Button 
              type="link" 
              icon={<ArrowLeftOutlined />} 
              onClick={() => navigate('/')}
            >
              返回
            </Button>
            <span>角色详情</span>
          </Space>
        }
      >
        <Descriptions title="角色信息" bordered>
          <Descriptions.Item label="角色名称">{character.name}</Descriptions.Item>
          <Descriptions.Item label="风格">
            {character.style ? <Tag color="blue">{character.style}</Tag> : '未设置'}
          </Descriptions.Item>
          <Descriptions.Item label="状态">
            <Tag color={getStatusColor(character.status)}>
              {getStatusText(character.status)}
            </Tag>
          </Descriptions.Item>
          <Descriptions.Item label="帧数">{character.frame_count}</Descriptions.Item>
          <Descriptions.Item label="创建时间">
            {new Date(character.created_at).toLocaleString()}
          </Descriptions.Item>
          <Descriptions.Item label="描述" span={3}>
            {character.description || '暂无描述'}
          </Descriptions.Item>
          <Descriptions.Item label="生成提示词" span={3}>
            {character.prompt || '暂无提示词'}
          </Descriptions.Item>
        </Descriptions>

        <Card 
          title="精灵图管理" 
          style={{ marginTop: 24 }}
          extra={
            <Space>
              {actionTypes.map(action => (
                <Button
                  key={action.value}
                  type="primary"
                  icon={<PlusOutlined />}
                  loading={loading}
                  onClick={() => handleCreateSprite(action.value, action.frames)}
                >
                  {action.label}
                </Button>
              ))}
            </Space>
          }
        >
          <List
            dataSource={sprites}
            renderItem={(sprite) => (
              <List.Item
                actions={[
                  <Button
                    key="regenerate"
                    type="link"
                    icon={<ReloadOutlined />}
                    onClick={() => {/* 重新生成逻辑 */}}
                    disabled={sprite.status === 'processing'}
                  >
                    重新生成
                  </Button>
                ]}
              >
                <List.Item.Meta
                  title={
                    <Space>
                      <span>{actionTypes.find(a => a.value === sprite.action_type)?.label || sprite.action_type}</span>
                      <Tag color={getStatusColor(sprite.status)}>
                        {getStatusText(sprite.status)}
                      </Tag>
                    </Space>
                  }
                  description={
                    <div>
                      <div>帧数: {sprite.frame_count}</div>
                      {sprite.status === 'processing' && (
                        <Progress 
                          percent={sprite.progress} 
                          size="small" 
                          style={{ marginTop: 8 }}
                        />
                      )}
                    </div>
                  }
                />
              </List.Item>
            )}
          />
        </Card>
      </Card>
    </div>
  );
};

export default CharacterDetail;
