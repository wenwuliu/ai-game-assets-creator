import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Form, 
  Select, 
  InputNumber, 
  Button, 
  message, 
  Progress, 
  List, 
  Tag, 
  Space,
  Divider,
  Alert
} from 'antd';
import { PlayCircleOutlined, ReloadOutlined } from '@ant-design/icons';
import { getCharacters, createSprite, getSprites, regenerateSprite, Character, Sprite } from '../services/api';

const { Option } = Select;

const SpriteGenerator: React.FC = () => {
  const [characters, setCharacters] = useState<Character[]>([]);
  const [sprites, setSprites] = useState<Sprite[]>([]);
  const [loading, setLoading] = useState(false);
  const [form] = Form.useForm();

  useEffect(() => {
    loadCharacters();
    loadSprites();
  }, []);

  const loadCharacters = async () => {
    try {
      const data = await getCharacters();
      setCharacters(data);
    } catch (error) {
      message.error('加载角色列表失败');
    }
  };

  const loadSprites = async () => {
    try {
      const data = await getSprites();
      setSprites(data);
    } catch (error) {
      message.error('加载精灵图列表失败');
    }
  };

  const handleGenerate = async (values: any) => {
    try {
      setLoading(true);
      await createSprite(values);
      message.success('精灵图生成任务已启动');
      form.resetFields();
      loadSprites();
    } catch (error) {
      message.error('启动生成任务失败');
    } finally {
      setLoading(false);
    }
  };

  const handleRegenerate = async (spriteId: number) => {
    try {
      await regenerateSprite(spriteId);
      message.success('重新生成任务已启动');
      loadSprites();
    } catch (error) {
      message.error('重新生成失败');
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

  return (
    <div>
      <Card title="精灵图生成器">
        <Alert
          message="MVP阶段说明"
          description="当前版本使用模拟数据演示精灵图生成流程。后续版本将集成真实的AI服务。"
          type="info"
          showIcon
          style={{ marginBottom: 24 }}
        />

        <Form
          form={form}
          layout="vertical"
          onFinish={handleGenerate}
          style={{ maxWidth: 600 }}
        >
          <Form.Item
            name="character_id"
            label="选择角色"
            rules={[{ required: true, message: '请选择角色' }]}
          >
            <Select placeholder="请选择要生成精灵图的角色">
              {characters.map(char => (
                <Option key={char.id} value={char.id}>
                  {char.name} ({char.style || '未设置风格'})
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="action_type"
            label="动作类型"
            rules={[{ required: true, message: '请选择动作类型' }]}
          >
            <Select placeholder="请选择动作类型">
              {actionTypes.map(action => (
                <Option key={action.value} value={action.value}>
                  {action.label} (推荐{action.frames}帧)
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="frame_count"
            label="帧数"
            rules={[{ required: true, message: '请输入帧数' }]}
          >
            <InputNumber 
              min={1} 
              max={20} 
              defaultValue={10}
              placeholder="请输入帧数"
            />
          </Form.Item>

          <Form.Item>
            <Button 
              type="primary" 
              htmlType="submit" 
              loading={loading}
              icon={<PlayCircleOutlined />}
            >
              开始生成
            </Button>
          </Form.Item>
        </Form>

        <Divider />

        <Card title="生成任务列表" size="small">
          <List
            dataSource={sprites}
            renderItem={(sprite) => (
              <List.Item
                actions={[
                  <Button
                    key="regenerate"
                    type="link"
                    icon={<ReloadOutlined />}
                    onClick={() => handleRegenerate(sprite.id)}
                    disabled={sprite.status === 'processing'}
                  >
                    重新生成
                  </Button>
                ]}
              >
                <List.Item.Meta
                  title={
                    <Space>
                      <span>
                        {characters.find(c => c.id === sprite.character_id)?.name || '未知角色'} - 
                        {actionTypes.find(a => a.value === sprite.action_type)?.label || sprite.action_type}
                      </span>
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

export default SpriteGenerator;
