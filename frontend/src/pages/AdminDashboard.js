import React, { useState, useEffect } from 'react';
import { Layout, Menu, Button, message, Modal, Form, Input, Select, Table, Card, Statistic, Row, Col } from 'antd';
import { Routes, Route, useNavigate, useLocation } from 'react-router-dom';
import { 
  DashboardOutlined, 
  UserOutlined, 
  BookOutlined, 
  HomeOutlined,
  CalendarOutlined,
  SettingOutlined,
  LogoutOutlined,
  PlusOutlined,
  PlayCircleOutlined,
  UploadOutlined
} from '@ant-design/icons';
import { Checkbox } from 'antd';
import { useAuth } from '../contexts/AuthContext';
import TimetableGrid from '../components/TimetableGrid';
import BulkUpload from '../components/BulkUpload';
import api from '../services/api';

const { Header, Sider, Content } = Layout;
const { Option } = Select;

const AdminDashboard = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [loading, setLoading] = useState(false);
  
  // Data states
  const [departments, setDepartments] = useState([]);
  const [teachers, setTeachers] = useState([]);
  const [subjects, setSubjects] = useState([]);
  const [rooms, setRooms] = useState([]);
  const [batches, setBatches] = useState([]);
  const [timetables, setTimetables] = useState([]);
  const [timetableEntries, setTimetableEntries] = useState([]);
  
  // Modal states
  const [departmentModal, setDepartmentModal] = useState(false);
  const [teacherModal, setTeacherModal] = useState(false);
  const [subjectModal, setSubjectModal] = useState(false);
  const [roomModal, setRoomModal] = useState(false);
  const [batchModal, setBatchModal] = useState(false);
  const [announcementModal, setAnnouncementModal] = useState(false);
  const [announcements, setAnnouncements] = useState([]);
  const [generateModal, setGenerateModal] = useState(false);

  const [form] = Form.useForm();

  useEffect(() => {
    fetchData();
  }, []);

  const fetchTimetableEntries = async () => {
    try {
      // Get published timetables first
      const timetablesResponse = await api.get('/timetable/timetables/');
      const publishedTimetables = (timetablesResponse.data.results || timetablesResponse.data)
        .filter(t => t.is_published);
      
      if (publishedTimetables.length > 0) {
        // Get entries for the latest published timetable
        const latestTimetable = publishedTimetables[publishedTimetables.length - 1];
        const entriesResponse = await api.get(`/timetable/entries/?timetable_id=${latestTimetable.id}`);
        setTimetableEntries(entriesResponse.data.results || entriesResponse.data);
      }
    } catch (error) {
      console.error('Failed to fetch timetable entries:', error);
    }
  };

  useEffect(() => {
    fetchTimetableEntries();
  }, []);

  const fetchData = async () => {
    try {
      const [deptRes, teacherRes, subjectRes, roomRes, batchRes, timetableRes, announcementsRes] = await Promise.all([
        api.get('/auth/departments/'),
        api.get('/auth/teachers/'),
        api.get('/timetable/subjects/'),
        api.get('/timetable/rooms/'),
        api.get('/auth/batches/'),
        api.get('/timetable/timetables/'),
        api.get('/notifications/announcements/')
      ]);
      
      setDepartments(deptRes.data.results || deptRes.data);
      setTeachers(teacherRes.data.results || teacherRes.data);
      setSubjects(subjectRes.data.results || subjectRes.data);
      setRooms(roomRes.data.results || roomRes.data);
      setBatches(batchRes.data.results || batchRes.data);
      setTimetables(timetableRes.data.results || timetableRes.data);
      setAnnouncements(announcementsRes.data.results || announcementsRes.data);
    } catch (error) {
      message.error('Failed to fetch data');
    }
  };

  const handleGenerateTimetable = async (values) => {
    setLoading(true);
    try {
      const response = await api.post('/timetable/generate/', values);
      message.success('Timetable generated successfully!');
      setGenerateModal(false);
      fetchData();
      fetchTimetableEntries(); // Refresh timetable entries
    } catch (error) {
      message.error('Failed to generate timetable');
      console.error('Generation error:', error.response?.data);
    } finally {
      setLoading(false);
    }
  };

  const handleAddDepartment = async (values) => {
    try {
      await api.post('/auth/departments/', values);
      message.success('Department added successfully!');
      setDepartmentModal(false);
      form.resetFields();
      fetchData();
    } catch (error) {
      message.error('Failed to add department');
    }
  };

  const handleAddTeacher = async (values) => {
    try {
      await api.post('/auth/teachers/create/', values);
      message.success('Teacher added successfully!');
      setTeacherModal(false);
      form.resetFields();
      fetchData();
    } catch (error) {
      message.error('Failed to add teacher: ' + (error.response?.data?.error || 'Unknown error'));
      console.error('Teacher creation error:', error.response?.data);
    }
  };

  const handleAddSubject = async (values) => {
    try {
      await api.post('/timetable/subjects/', values);
      message.success('Subject added successfully!');
      setSubjectModal(false);
      form.resetFields();
      fetchData();
    } catch (error) {
      message.error('Failed to add subject');
    }
  };

  const handleAddRoom = async (values) => {
    try {
      await api.post('/timetable/rooms/', values);
      message.success('Room added successfully!');
      setRoomModal(false);
      form.resetFields();
      fetchData();
    } catch (error) {
      message.error('Failed to add room');
    }
  };

  const handleAddBatch = async (values) => {
    try {
      await api.post('/auth/batches/', values);
      message.success('Batch added successfully!');
      setBatchModal(false);
      form.resetFields();
      fetchData();
    } catch (error) {
      message.error('Failed to add batch');
    }
  };

  const handleCreateAnnouncement = async (values) => {
    try {
      const announcementData = {
        title: values.title,
        content: values.content,
        is_global: values.is_global || false
      };
      
      // Only add target_batches if not global
      if (!values.is_global && values.target_batches) {
        announcementData.target_batches = values.target_batches;
      }
      
      console.log('Sending announcement data:', announcementData);
      
      const response = await api.post('/notifications/announcements/', announcementData);
      console.log('Announcement created:', response.data);
      
      message.success('Announcement created successfully!');
      setAnnouncementModal(false);
      form.resetFields();
      fetchData();
    } catch (error) {
      console.error('Full error:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      
      const errorMsg = error.response?.data?.detail || 
                      error.response?.data?.error || 
                      JSON.stringify(error.response?.data) || 
                      'Unknown error';
      
      message.error('Failed to create announcement: ' + errorMsg);
    }
  };

  const handlePublishTimetable = async (timetableId) => {
    try {
      await api.post(`/timetable/publish/${timetableId}/`);
      message.success('Timetable published successfully!');
      fetchData();
      fetchTimetableEntries(); // Refresh timetable entries
    } catch (error) {
      message.error('Failed to publish timetable');
    }
  };

  const menuItems = [
    { key: '/admin', icon: <DashboardOutlined />, label: 'Dashboard' },
    { key: '/admin/departments', icon: <HomeOutlined />, label: 'Departments' },
    { key: '/admin/teachers', icon: <UserOutlined />, label: 'Teachers' },
    { key: '/admin/subjects', icon: <BookOutlined />, label: 'Subjects' },
    { key: '/admin/rooms', icon: <HomeOutlined />, label: 'Rooms' },
    { key: '/admin/batches', icon: <UserOutlined />, label: 'Batches' },
    { key: '/admin/bulk-upload', icon: <UploadOutlined />, label: 'Bulk Upload' },
    { key: '/admin/announcements', icon: <BookOutlined />, label: 'Announcements' },
    { key: '/admin/timetable', icon: <CalendarOutlined />, label: 'Timetable' },
    { key: '/admin/settings', icon: <SettingOutlined />, label: 'Settings' },
  ];

  const DashboardOverview = () => (
    <div>
      <Row gutter={16} style={{ marginBottom: 24 }}>
        <Col span={8}>
          <Card>
            <Statistic title="Total Teachers" value={teachers.length} />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="Total Subjects" value={subjects.length} />
          </Card>
        </Col>
        <Col span={8}>
          <Card>
            <Statistic title="Total Rooms" value={rooms.length} />
          </Card>
        </Col>
      </Row>
      
      <Card title="Recent Timetables" extra={
        <Button 
          type="primary" 
          icon={<PlusOutlined />}
          onClick={() => setGenerateModal(true)}
        >
          Generate New Timetable
        </Button>
      }>
        <Table
          dataSource={timetables}
          columns={[
            { title: 'Name', dataIndex: 'name', key: 'name' },
            { title: 'Semester', dataIndex: 'semester', key: 'semester' },
            { title: 'Academic Year', dataIndex: 'academic_year', key: 'academic_year' },
            { title: 'Status', dataIndex: 'is_published', key: 'is_published',
              render: (published) => published ? 'Published' : 'Draft' },
            { title: 'Actions', key: 'actions',
              render: (_, record) => (
                <Button 
                  type="primary" 
                  size="small"
                  disabled={record.is_published}
                  onClick={() => handlePublishTimetable(record.id)}
                >
                  {record.is_published ? 'Published' : 'Publish'}
                </Button>
              )}
          ]}
          rowKey="id"
        />
      </Card>
    </div>
  );

  const DepartmentsView = () => (
    <Card title="Departments" extra={
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setDepartmentModal(true)}>
        Add Department
      </Button>
    }>
      <Table
        dataSource={departments}
        columns={[
          { title: 'Name', dataIndex: 'name', key: 'name' },
          { title: 'Code', dataIndex: 'code', key: 'code' },
          { title: 'Head', dataIndex: 'head', key: 'head', render: (head) => head?.first_name || 'Not Assigned' }
        ]}
        rowKey="id"
      />
    </Card>
  );

  const TeachersView = () => (
    <Card title="Teachers" extra={
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setTeacherModal(true)}>
        Add Teacher
      </Button>
    }>
      <Table
        dataSource={teachers}
        columns={[
          { title: 'Name', dataIndex: 'user', key: 'name', render: (user) => `${user?.first_name} ${user?.last_name}` },
          { title: 'Teacher ID', dataIndex: 'teacher_id', key: 'teacher_id' },
          { title: 'Department', dataIndex: 'department_name', key: 'department' },
          { title: 'Max Hours/Week', dataIndex: 'max_hours_per_week', key: 'max_hours' }
        ]}
        rowKey="id"
      />
    </Card>
  );

  const SubjectsView = () => (
    <Card title="Subjects" extra={
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setSubjectModal(true)}>
        Add Subject
      </Button>
    }>
      <Table
        dataSource={subjects}
        columns={[
          { title: 'Name', dataIndex: 'name', key: 'name' },
          { title: 'Code', dataIndex: 'code', key: 'code' },
          { title: 'Department', dataIndex: 'department_name', key: 'department' },
          { title: 'Semester', dataIndex: 'semester', key: 'semester' },
          { title: 'Type', dataIndex: 'subject_type', key: 'type' },
          { title: 'Credits', dataIndex: 'credit_hours', key: 'credits' }
        ]}
        rowKey="id"
      />
    </Card>
  );

  const RoomsView = () => (
    <Card title="Rooms" extra={
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setRoomModal(true)}>
        Add Room
      </Button>
    }>
      <Table
        dataSource={rooms}
        columns={[
          { title: 'Name', dataIndex: 'name', key: 'name' },
          { title: 'Room ID', dataIndex: 'room_id', key: 'room_id' },
          { title: 'Type', dataIndex: 'room_type', key: 'type' },
          { title: 'Capacity', dataIndex: 'capacity', key: 'capacity' },
          { title: 'Department', dataIndex: 'department_name', key: 'department' }
        ]}
        rowKey="id"
      />
    </Card>
  );

  const BatchesView = () => (
    <Card title="Batches" extra={
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setBatchModal(true)}>
        Add Batch
      </Button>
    }>
      <Table
        dataSource={batches}
        columns={[
          { title: 'Batch ID', dataIndex: 'batch_id', key: 'batch_id' },
          { title: 'Department', dataIndex: 'department_name', key: 'department' },
          { title: 'Semester', dataIndex: 'semester', key: 'semester' },
          { title: 'Strength', dataIndex: 'strength', key: 'strength' }
        ]}
        rowKey="id"
      />
    </Card>
  );

  const AnnouncementsView = () => (
    <Card title="Announcements" extra={
      <Button type="primary" icon={<PlusOutlined />} onClick={() => setAnnouncementModal(true)}>
        Create Announcement
      </Button>
    }>
      <Table
        dataSource={announcements}
        columns={[
          { title: 'Title', dataIndex: 'title', key: 'title' },
          { title: 'Content', dataIndex: 'content', key: 'content', ellipsis: true },
          { title: 'Type', dataIndex: 'is_global', key: 'type', 
            render: (isGlobal) => isGlobal ? 'Global' : 'Batch Specific' },
          { title: 'Created', dataIndex: 'created_at', key: 'created_at',
            render: (date) => new Date(date).toLocaleDateString() }
        ]}
        rowKey="id"
      />
    </Card>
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
            <Route path="/departments" element={<DepartmentsView />} />
            <Route path="/teachers" element={<TeachersView />} />
            <Route path="/subjects" element={<SubjectsView />} />
            <Route path="/rooms" element={<RoomsView />} />
            <Route path="/batches" element={<BatchesView />} />
            <Route path="/bulk-upload" element={<BulkUpload />} />
            <Route path="/announcements" element={<AnnouncementsView />} />
            <Route path="/timetable" element={
              <TimetableGrid 
                entries={timetableEntries} 
                title="Published Timetable" 
              />
            } />
          </Routes>
        </Content>
      </Layout>

      {/* Generate Timetable Modal */}
      <Modal
        title="Generate New Timetable"
        open={generateModal}
        onCancel={() => setGenerateModal(false)}
        footer={null}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleGenerateTimetable}
        >
          <Form.Item
            name="semester"
            label="Semester"
            rules={[{ required: true }]}
          >
            <Select placeholder="Select semester">
              {[1,2,3,4,5,6,7,8].map(sem => (
                <Option key={sem} value={sem}>{sem}</Option>
              ))}
            </Select>
          </Form.Item>
          
          <Form.Item
            name="academic_year"
            label="Academic Year"
            rules={[{ required: true }]}
          >
            <Input placeholder="e.g., 2023-24" />
          </Form.Item>
          
          <Form.Item>
            <Button 
              type="primary" 
              htmlType="submit" 
              loading={loading}
              icon={<PlayCircleOutlined />}
              block
            >
              Generate Timetable
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* Add Department Modal */}
      <Modal
        title="Add Department"
        open={departmentModal}
        onCancel={() => setDepartmentModal(false)}
        footer={null}
      >
        <Form layout="vertical" onFinish={handleAddDepartment}>
          <Form.Item name="name" label="Department Name" rules={[{ required: true }]}>
            <Input placeholder="e.g., Computer Science Engineering" />
          </Form.Item>
          <Form.Item name="code" label="Department Code" rules={[{ required: true }]}>
            <Input placeholder="e.g., CSE" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              Add Department
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* Add Subject Modal */}
      <Modal
        title="Add Subject"
        open={subjectModal}
        onCancel={() => setSubjectModal(false)}
        footer={null}
      >
        <Form layout="vertical" onFinish={handleAddSubject}>
          <Form.Item name="subject_id" label="Subject ID" rules={[{ required: true }]}>
            <Input placeholder="e.g., CS501" />
          </Form.Item>
          <Form.Item name="name" label="Subject Name" rules={[{ required: true }]}>
            <Input placeholder="e.g., Database Management Systems" />
          </Form.Item>
          <Form.Item name="code" label="Subject Code" rules={[{ required: true }]}>
            <Input placeholder="e.g., DBMS" />
          </Form.Item>
          <Form.Item name="department" label="Department" rules={[{ required: true }]}>
            <Select placeholder="Select department">
              {departments.map(dept => (
                <Option key={dept.id} value={dept.id}>{dept.name}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="semester" label="Semester" rules={[{ required: true }]}>
            <Select placeholder="Select semester">
              {[1,2,3,4,5,6,7,8].map(sem => (
                <Option key={sem} value={sem}>{sem}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="subject_type" label="Subject Type" rules={[{ required: true }]}>
            <Select placeholder="Select type">
              <Option value="lecture">Lecture</Option>
              <Option value="lab">Lab</Option>
              <Option value="tutorial">Tutorial</Option>
            </Select>
          </Form.Item>
          <Form.Item name="credit_hours" label="Credit Hours" rules={[{ required: true }]}>
            <Input type="number" placeholder="e.g., 4" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              Add Subject
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* Add Room Modal */}
      <Modal
        title="Add Room"
        open={roomModal}
        onCancel={() => setRoomModal(false)}
        footer={null}
      >
        <Form layout="vertical" onFinish={handleAddRoom}>
          <Form.Item name="room_id" label="Room ID" rules={[{ required: true }]}>
            <Input placeholder="e.g., R101" />
          </Form.Item>
          <Form.Item name="name" label="Room Name" rules={[{ required: true }]}>
            <Input placeholder="e.g., Room 101" />
          </Form.Item>
          <Form.Item name="room_type" label="Room Type" rules={[{ required: true }]}>
            <Select placeholder="Select type">
              <Option value="classroom">Classroom</Option>
              <Option value="lab">Lab</Option>
              <Option value="seminar">Seminar Hall</Option>
            </Select>
          </Form.Item>
          <Form.Item name="capacity" label="Capacity" rules={[{ required: true }]}>
            <Input type="number" placeholder="e.g., 60" />
          </Form.Item>
          <Form.Item name="department" label="Department">
            <Select placeholder="Select department">
              {departments.map(dept => (
                <Option key={dept.id} value={dept.id}>{dept.name}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              Add Room
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* Add Teacher Modal */}
      <Modal
        title="Add Teacher"
        open={teacherModal}
        onCancel={() => setTeacherModal(false)}
        footer={null}
      >
        <Form layout="vertical" onFinish={handleAddTeacher}>
          <Form.Item name="username" label="Username" rules={[{ required: true }]}>
            <Input placeholder="e.g., teacher2" />
          </Form.Item>
          <Form.Item name="email" label="Email" rules={[{ required: true, type: 'email' }]}>
            <Input placeholder="e.g., teacher2@test.com" />
          </Form.Item>
          <Form.Item name="first_name" label="First Name" rules={[{ required: true }]}>
            <Input placeholder="e.g., John" />
          </Form.Item>
          <Form.Item name="last_name" label="Last Name" rules={[{ required: true }]}>
            <Input placeholder="e.g., Smith" />
          </Form.Item>
          <Form.Item name="teacher_id" label="Teacher ID" rules={[{ required: true }]}>
            <Input placeholder="e.g., T002" />
          </Form.Item>
          <Form.Item name="department" label="Department" rules={[{ required: true }]}>
            <Select placeholder="Select department">
              {departments.map(dept => (
                <Option key={dept.id} value={dept.id}>{dept.name}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="max_hours_per_week" label="Max Hours Per Week">
            <Input type="number" placeholder="20" defaultValue={20} />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              Add Teacher
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* Add Batch Modal */}
      <Modal
        title="Add Batch"
        open={batchModal}
        onCancel={() => setBatchModal(false)}
        footer={null}
      >
        <Form layout="vertical" onFinish={handleAddBatch}>
          <Form.Item name="batch_id" label="Batch ID" rules={[{ required: true }]}>
            <Input placeholder="e.g., CSE-A" />
          </Form.Item>
          <Form.Item name="department" label="Department" rules={[{ required: true }]}>
            <Select placeholder="Select department">
              {departments.map(dept => (
                <Option key={dept.id} value={dept.id}>{dept.name}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="semester" label="Semester" rules={[{ required: true }]}>
            <Select placeholder="Select semester">
              {[1,2,3,4,5,6,7,8].map(sem => (
                <Option key={sem} value={sem}>{sem}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="strength" label="Strength" rules={[{ required: true }]}>
            <Input type="number" placeholder="e.g., 60" />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              Add Batch
            </Button>
          </Form.Item>
        </Form>
      </Modal>

      {/* Create Announcement Modal */}
      <Modal
        title="Create Announcement"
        open={announcementModal}
        onCancel={() => setAnnouncementModal(false)}
        footer={null}
      >
        <Form layout="vertical" onFinish={handleCreateAnnouncement}>
          <Form.Item name="title" label="Title" rules={[{ required: true }]}>
            <Input placeholder="e.g., Important Notice" />
          </Form.Item>
          <Form.Item name="content" label="Content" rules={[{ required: true }]}>
            <Input.TextArea rows={4} placeholder="Enter announcement content..." />
          </Form.Item>
          <Form.Item name="is_global" valuePropName="checked">
            <Checkbox>Global Announcement (All Users)</Checkbox>
          </Form.Item>
          <Form.Item name="target_batches" label="Target Batches" dependencies={['is_global']}>
            <Select mode="multiple" placeholder="Select batches (leave empty for global)">
              {batches.map(batch => (
                <Option key={batch.id} value={batch.id}>{batch.batch_id}</Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" block>
              Create Announcement
            </Button>
          </Form.Item>
        </Form>
      </Modal>
    </Layout>
  );
};

export default AdminDashboard;