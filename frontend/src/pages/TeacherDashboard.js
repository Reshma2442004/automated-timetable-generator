import React, { useState, useEffect } from 'react';
import { Layout, Menu, Button, Card, Form, DatePicker, Input, message, Table, Tag } from 'antd';
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom';
import { 
  DashboardOutlined, 
  CalendarOutlined, 
  BellOutlined,
  UserOutlined,
  LogoutOutlined,
  PlusOutlined
} from '@ant-design/icons';
import { useAuth } from '../contexts/AuthContext';
import TimetableGrid from '../components/TimetableGrid';
import api from '../services/api';
import moment from 'moment';

const { Header, Sider, Content } = Layout;
const { TextArea } = Input;

const TeacherDashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [timetableEntries, setTimetableEntries] = useState([]);
  const [leaves, setLeaves] = useState([]);
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(false);

  const [form] = Form.useForm();

  useEffect(() => {
    fetchMyTimetable();
    fetchLeaves();
    fetchNotifications();
  }, []);

  const fetchMyTimetable = async () => {
    try {
      const response = await api.get('/timetable/my-timetable/');
      setTimetableEntries(response.data);
    } catch (error) {
      message.error('Failed to fetch timetable');
    }
  };

  const fetchLeaves = async () => {
    try {
      const response = await api.get('/timetable/leaves/');
      setLeaves(response.data.results || response.data);
    } catch (error) {
      message.error('Failed to fetch leaves');
    }
  };

  const fetchNotifications = async () => {
    try {
      const response = await api.get('/notifications/');
      setNotifications(response.data.results || response.data);
    } catch (error) {
      message.error('Failed to fetch notifications');
    }
  };

  const handleLeaveApplication = async (values) => {
    setLoading(true);
    try {
      const leaveData = {
        start_date: values.dates[0].format('YYYY-MM-DD'),
        end_date: values.dates[1].format('YYYY-MM-DD'),
        reason: values.reason
      };
      
      await api.post('/timetable/leaves/', leaveData);
      message.success('Leave application submitted successfully!');
      form.resetFields();
      fetchLeaves();
    } catch (error) {
      message.error('Failed to submit leave application: ' + (error.response?.data?.error || 'Unknown error'));
      console.error('Leave application error:', error.response?.data);
    } finally {
      setLoading(false);
    }
  };

  const menuItems = [
    { key: '/teacher', icon: <DashboardOutlined />, label: 'Dashboard' },
    { key: '/teacher/timetable', icon: <CalendarOutlined />, label: 'My Timetable' },
    { key: '/teacher/leaves', icon: <UserOutlined />, label: 'Leave Management' },
    { key: '/teacher/notifications', icon: <BellOutlined />, label: 'Notifications' },
  ];

  const DashboardOverview = () => (
    <div>
      <Card title="Today's Classes" style={{ marginBottom: 24 }}>
        {timetableEntries
          .filter(entry => entry.day === moment().format('dddd').toLowerCase())
          .map(entry => (
            <Card.Grid key={entry.id} style={{ width: '25%' }}>
              <div>
                <h4>{entry.subject_name}</h4>
                <p>{entry.start_time} - {entry.end_time}</p>
                <p>{entry.room_name}</p>
                <Tag color="blue">{entry.batch_name}</Tag>
              </div>
            </Card.Grid>
          ))}
      </Card>

      <Card title="Recent Notifications">
        {notifications.slice(0, 5).map(notification => (
          <Card.Grid key={notification.id} style={{ width: '100%' }}>
            <div>
              <h4>{notification.title}</h4>
              <p>{notification.message}</p>
              <small>{moment(notification.created_at).fromNow()}</small>
            </div>
          </Card.Grid>
        ))}
      </Card>
    </div>
  );

  const LeaveManagement = () => (
    <div>
      <Card title="Apply for Leave" style={{ marginBottom: 24 }}>
        <Form
          form={form}
          layout="vertical"
          onFinish={handleLeaveApplication}
        >
          <Form.Item
            name="dates"
            label="Leave Dates"
            rules={[{ required: true, message: 'Please select leave dates' }]}
          >
            <DatePicker.RangePicker style={{ width: '100%' }} />
          </Form.Item>
          
          <Form.Item
            name="reason"
            label="Reason"
            rules={[{ required: true, message: 'Please provide reason' }]}
          >
            <TextArea rows={4} placeholder="Enter reason for leave" />
          </Form.Item>
          
          <Form.Item>
            <Button 
              type="primary" 
              htmlType="submit" 
              loading={loading}
              icon={<PlusOutlined />}
            >
              Submit Leave Application
            </Button>
          </Form.Item>
        </Form>
      </Card>

      <Card title="Leave History">
        <Table
          dataSource={leaves}
          columns={[
            { title: 'Start Date', dataIndex: 'start_date', key: 'start_date' },
            { title: 'End Date', dataIndex: 'end_date', key: 'end_date' },
            { title: 'Reason', dataIndex: 'reason', key: 'reason' },
            { title: 'Status', dataIndex: 'status', key: 'status',
              render: (status) => (
                <Tag color={
                  status === 'approved' ? 'green' : 
                  status === 'rejected' ? 'red' : 'orange'
                }>
                  {status.toUpperCase()}
                </Tag>
              )
            },
            { title: 'Applied At', dataIndex: 'applied_at', key: 'applied_at',
              render: (date) => moment(date).format('DD/MM/YYYY')
            }
          ]}
          rowKey="id"
        />
      </Card>
    </div>
  );

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Sider trigger={null} collapsible collapsed={collapsed}>
        <div style={{ 
          height: 32, 
          margin: 16, 
          background: 'rgba(255, 255, 255, 0.3)',
          borderRadius: 6,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'white',
          fontWeight: 'bold'
        }}>
          {collapsed ? 'SE' : 'ScheduleEase'}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
        />
      </Sider>
      
      <Layout>
        <Header style={{ 
          padding: '0 16px', 
          background: '#fff',
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center'
        }}>
          <Button
            type="text"
            onClick={() => setCollapsed(!collapsed)}
            style={{ fontSize: 16, width: 64, height: 64 }}
          >
            {collapsed ? '>' : '<'}
          </Button>
          
          <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
            <span>Welcome, {user?.first_name} {user?.last_name}</span>
            <Button 
              type="primary" 
              danger 
              icon={<LogoutOutlined />}
              onClick={logout}
            >
              Logout
            </Button>
          </div>
        </Header>
        
        <Content style={{ margin: '24px 16px', padding: 24, background: '#fff' }}>
          <Routes>
            <Route path="/" element={<DashboardOverview />} />
            <Route path="/timetable" element={
              <TimetableGrid 
                entries={timetableEntries} 
                title="My Timetable" 
              />
            } />
            <Route path="/leaves" element={<LeaveManagement />} />
            <Route path="/notifications" element={
              <Card title="All Notifications">
                {notifications.map(notification => (
                  <Card.Grid key={notification.id} style={{ width: '100%' }}>
                    <div>
                      <h4>{notification.title}</h4>
                      <p>{notification.message}</p>
                      <small>{moment(notification.created_at).fromNow()}</small>
                    </div>
                  </Card.Grid>
                ))}
              </Card>
            } />
          </Routes>
        </Content>
      </Layout>
    </Layout>
  );
};

export default TeacherDashboard;