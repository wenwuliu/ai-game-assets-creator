import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Form, 
  Input, 
  Select, 
  Button, 
  message, 
  Space, 
  Divider,
  Alert,
  InputNumber,
  Tag,
  Descriptions,
  Row,
  Col,
  Typography
} from 'antd';
import { SaveOutlined, TestConnectionOutlined, ReloadOutlined } from '@ant-design/icons';
import { settingsAPI } from '../services/api';

const { Option } = Select;
const { Title, Text } = Typography;

interface VolcengineConfig {
  access_key: string;
  secret_key: string;
  region: string;
  image_model: string;
  video_model: string;
}

interface SystemConfig {
  max_concurrent_tasks: number;
  task_timeout: number;
  max_file_size: number;
}

interface ConfigData {
  volcengine: VolcengineConfig;
  system: SystemConfig;
  supported_models: {
    image: Array<{ value: string; label: string; description: string }>;
    video: Array<{ value: string; label: string; description: string }>;
  };
  supported_styles: Array<{ value: string; label: string; description: string }>;
  supported_qualities: Array<{ value: string; label: string; description: string }>;
}

const Settings: React.FC = () => {
  const [config, setConfig] = useState<ConfigData | null>(null);
  const [loading, setLoading] = useState(false);
  const [testing, setTesting] = useState(false);
  const [volcengineForm] = Form.useForm();
  const [systemForm] = Form.useForm();

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    try {
      setLoading(true);
      const data = await settingsAPI.getConfig();
      setConfig(data);
      
      // 设置表单初始值
      volcengineForm.setFieldsValue(data.volcengine);
      systemForm.setFieldsValue(data.system);
    } catch (error) {
      message.error('加载配置失败');
    } finally {
      setLoading(false);
    }
  };

  const handleVolcengineSave = async (values: VolcengineConfig) => {
    try {
      setLoading(true);
      await settingsAPI.updateVolcengineConfig(values);
      message.success('火山引擎配置保存成功');
      loadConfig(); // 重新加载配置
    } catch (error) {
      message.error('保存配置失败');
    } finally {
      setLoading(false);
    }
  };

  const handleSystemSave = async (values: SystemConfig) => {
    try {
      setLoading(true);
      await settingsAPI.updateSystemConfig(values);
      message.success('系统配置保存成功');
      loadConfig(); // 重新加载配置
    } catch (error) {
      message.error('保存配置失败');
    } finally {
      setLoading(false);
    }
  };

  const handleTestConnection = async () => {
    try {
      setTesting(true);
      const values = volcengineForm.getFieldsValue();
      const result = await settingsAPI.testVolcengineConfig(values);
      message.success(`连接测试成功！可用模型：图片${result.available_models.image}个，视频${result.available_models.video}个`);
    } catch (error) {
      message.error('连接测试失败');
    } finally {
      setTesting(false);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 B';
    const k = 1024;
    const sizes = ['B', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  if (!config) {
    return <div>加载中...</div>;
  }

  return (
    <div>
      <Title level={2}>系统设置</Title>
      
      {/* 火山引擎配置 */}
      <Card 
        title="火山引擎API配置" 
        style={{ marginBottom: 24 }}
        extra={
          <Space>
            <Button 
              icon={<TestConnectionOutlined />} 
              loading={testing}
              onClick={handleTestConnection}
            >
              测试连接
            </Button>
            <Button 
              type="primary" 
              icon={<SaveOutlined />}
              onClick={() => volcengineForm.submit()}
              loading={loading}
            >
              保存配置
            </Button>
          </Space>
        }
      >
        <Alert
          message="配置说明"
          description="请配置火山引擎的Access Key和Secret Key，以及选择相应的图片和视频生成模型。配置完成后可以点击'测试连接'验证API是否可用。"
          type="info"
          showIcon
          style={{ marginBottom: 24 }}
        />

        <Form
          form={volcengineForm}
          layout="vertical"
          onFinish={handleVolcengineSave}
        >
          <Row gutter={16}>
            <Col span={12}>
              <Form.Item
                name="access_key"
                label="Access Key"
                rules={[{ required: true, message: '请输入Access Key' }]}
              >
                <Input.Password placeholder="请输入火山引擎Access Key" />
              </Form.Item>
            </Col>
            <Col span={12}>
              <Form.Item
                name="secret_key"
                label="Secret Key"
                rules={[{ required: true, message: '请输入Secret Key' }]}
              >
                <Input.Password placeholder="请输入火山引擎Secret Key" />
              </Form.Item>
            </Col>
          </Row>

          <Row gutter={16}>
            <Col span={8}>
              <Form.Item
                name="region"
                label="区域"
                rules={[{ required: true, message: '请选择区域' }]}
              >
                <Select placeholder="请选择区域">
                  <Option value="cn-north-1">华北1（北京）</Option>
                  <Option value="cn-south-1">华南1（广州）</Option>
                  <Option value="cn-east-1">华东1（上海）</Option>
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="image_model"
                label="图片生成模型"
                rules={[{ required: true, message: '请选择图片生成模型' }]}
              >
                <Select placeholder="请选择图片生成模型">
                  {config.supported_models.image.map(model => (
                    <Option key={model.value} value={model.value}>
                      {model.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="video_model"
                label="视频生成模型"
                rules={[{ required: true, message: '请选择视频生成模型' }]}
              >
                <Select placeholder="请选择视频生成模型">
                  {config.supported_models.video.map(model => (
                    <Option key={model.value} value={model.value}>
                      {model.label}
                    </Option>
                  ))}
                </Select>
              </Form.Item>
            </Col>
          </Row>
        </Form>

        <Divider />

        <Title level={4}>支持的风格和质量</Title>
        <Row gutter={16}>
          <Col span={12}>
            <Text strong>支持的风格：</Text>
            <div style={{ marginTop: 8 }}>
              {config.supported_styles.map(style => (
                <Tag key={style.value} style={{ marginBottom: 4 }}>
                  {style.label}
                </Tag>
              ))}
            </div>
          </Col>
          <Col span={12}>
            <Text strong>支持的图片质量：</Text>
            <div style={{ marginTop: 8 }}>
              {config.supported_qualities.map(quality => (
                <Tag key={quality.value} style={{ marginBottom: 4 }}>
                  {quality.label}
                </Tag>
              ))}
            </div>
          </Col>
        </Row>
      </Card>

      {/* 系统配置 */}
      <Card 
        title="系统配置" 
        style={{ marginBottom: 24 }}
        extra={
          <Button 
            type="primary" 
            icon={<SaveOutlined />}
            onClick={() => systemForm.submit()}
            loading={loading}
          >
            保存配置
          </Button>
        }
      >
        <Form
          form={systemForm}
          layout="vertical"
          onFinish={handleSystemSave}
        >
          <Row gutter={16}>
            <Col span={8}>
              <Form.Item
                name="max_concurrent_tasks"
                label="最大并发任务数"
                rules={[
                  { required: true, message: '请输入最大并发任务数' },
                  { type: 'number', min: 1, max: 10, message: '并发任务数必须在1-10之间' }
                ]}
              >
                <InputNumber 
                  min={1} 
                  max={10} 
                  style={{ width: '100%' }}
                  placeholder="1-10"
                />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="task_timeout"
                label="任务超时时间（秒）"
                rules={[
                  { required: true, message: '请输入任务超时时间' },
                  { type: 'number', min: 60, max: 1800, message: '超时时间必须在60-1800秒之间' }
                ]}
              >
                <InputNumber 
                  min={60} 
                  max={1800} 
                  style={{ width: '100%' }}
                  placeholder="60-1800"
                />
              </Form.Item>
            </Col>
            <Col span={8}>
              <Form.Item
                name="max_file_size"
                label="最大文件大小"
                rules={[
                  { required: true, message: '请输入最大文件大小' },
                  { type: 'number', min: 1024*1024, max: 100*1024*1024, message: '文件大小必须在1MB-100MB之间' }
                ]}
              >
                <InputNumber 
                  min={1024*1024} 
                  max={100*1024*1024} 
                  style={{ width: '100%' }}
                  placeholder="1MB-100MB"
                  formatter={(value) => formatFileSize(value || 0)}
                  parser={(value) => value ? parseInt(value.replace(/[^\d]/g, '')) : 0}
                />
              </Form.Item>
            </Col>
          </Row>
        </Form>
      </Card>

      {/* 服务状态 */}
      <Card title="服务状态">
        <Row gutter={16}>
          <Col span={12}>
            <Title level={4}>火山引擎API状态</Title>
            <Button 
              icon={<ReloadOutlined />} 
              onClick={loadConfig}
              loading={loading}
            >
              刷新状态
            </Button>
            <div style={{ marginTop: 16 }}>
              <Descriptions column={1} size="small">
                <Descriptions.Item label="Access Key">
                  {config.volcengine.access_key ? '已配置' : '未配置'}
                </Descriptions.Item>
                <Descriptions.Item label="Secret Key">
                  {config.volcengine.secret_key ? '已配置' : '未配置'}
                </Descriptions.Item>
                <Descriptions.Item label="区域">
                  {config.volcengine.region}
                </Descriptions.Item>
                <Descriptions.Item label="图片模型">
                  {config.volcengine.image_model}
                </Descriptions.Item>
                <Descriptions.Item label="视频模型">
                  {config.volcengine.video_model}
                </Descriptions.Item>
              </Descriptions>
            </div>
          </Col>
          <Col span={12}>
            <Title level={4}>系统状态</Title>
            <div style={{ marginTop: 16 }}>
              <Descriptions column={1} size="small">
                <Descriptions.Item label="最大并发任务">
                  {config.system.max_concurrent_tasks}
                </Descriptions.Item>
                <Descriptions.Item label="任务超时时间">
                  {config.system.task_timeout}秒
                </Descriptions.Item>
                <Descriptions.Item label="最大文件大小">
                  {formatFileSize(config.system.max_file_size)}
                </Descriptions.Item>
              </Descriptions>
            </div>
          </Col>
        </Row>
      </Card>
    </div>
  );
};

export default Settings;
