import React from 'react';
import { Layout as AntLayout, Menu, Button, Space } from 'antd';
import { Link, useLocation } from 'react-router-dom';
import { 
  UserOutlined, 
  PictureOutlined, 
  SettingOutlined,
  PlusOutlined
} from '@ant-design/icons';

const { Header, Content, Sider } = AntLayout;

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const location = useLocation();

  const menuItems = [
    {
      key: '/',
      icon: <UserOutlined />,
      label: <Link to="/">角色管理</Link>,
    },
    {
      key: '/sprites/generate',
      icon: <PictureOutlined />,
      label: <Link to="/sprites/generate">精灵图生成</Link>,
    },
    {
      key: '/settings',
      icon: <SettingOutlined />,
      label: <Link to="/settings">设置</Link>,
    },
  ];

  return (
    <AntLayout style={{ minHeight: '100vh' }}>
      <Header style={{ 
        background: '#fff', 
        padding: '0 24px',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between'
      }}>
        <div style={{ fontSize: '20px', fontWeight: 'bold', color: '#1890ff' }}>
          AI Game Assets Creator
        </div>
        <Space>
          <Button type="primary" icon={<PlusOutlined />}>
            新建角色
          </Button>
        </Space>
      </Header>
      
      <AntLayout>
        <Sider width={200} style={{ background: '#fff' }}>
          <Menu
            mode="inline"
            selectedKeys={[location.pathname]}
            style={{ height: '100%', borderRight: 0 }}
            items={menuItems}
          />
        </Sider>
        
        <div style={{ padding: '24px' }}>
          <Content style={{
            background: '#fff',
            padding: '24px',
            margin: 0,
            minHeight: 280,
            borderRadius: '8px'
          }}>
            {children}
          </Content>
        </div>
      </AntLayout>
    </AntLayout>
  );
};

export default Layout;
