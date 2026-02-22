import React from 'react';
import { Card, Tag, Empty } from 'antd';
import moment from 'moment';

const TimetableGrid = ({ entries = [], title = "Timetable" }) => {
  const days = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday'];
  const timeSlots = [
    { slot: 1, time: '09:00-10:00' },
    { slot: 2, time: '10:00-11:00' },
    { slot: 3, time: '11:00-12:00' },
    { slot: 4, time: '12:00-13:00' },
    { slot: 5, time: '14:00-15:00' },
    { slot: 6, time: '15:00-16:00' },
    { slot: 7, time: '16:00-17:00' },
    { slot: 8, time: '17:00-18:00' }
  ];

  const getEntryForSlot = (day, slotNumber) => {
    return entries.find(entry => {
      // Handle both direct day property and nested time_slot day
      const entryDay = entry.day || entry.time_slot?.day;
      const entrySlot = entry.time_slot?.slot_number || entry.slot_number;
      
      return entryDay === day && entrySlot === slotNumber;
    });
  };

  const getSubjectTypeColor = (type) => {
    switch (type) {
      case 'lab': return '#f5576c';
      case 'tutorial': return '#00f2fe';
      default: return '#667eea';
    }
  };

  if (!entries || entries.length === 0) {
    return (
      <Card title={title}>
        <Empty description="No timetable data available" />
      </Card>
    );
  }

  return (
    <Card title={title} style={{ marginBottom: 24 }}>
      <div className="timetable-grid">
        {/* Header row */}
        <div className="time-slot">Time</div>
        {days.map(day => (
          <div key={day} className="time-slot">
            {day.charAt(0).toUpperCase() + day.slice(1)}
          </div>
        ))}

        {/* Time slots and entries */}
        {timeSlots.map(({ slot, time }) => (
          <React.Fragment key={slot}>
            <div className="time-slot">{time}</div>
            {days.map(day => {
              const entry = getEntryForSlot(day, slot);
              return (
                <div key={`${day}-${slot}`} className="timetable-cell">
                  {entry ? (
                    <div 
                      className="class-entry"
                      style={{ 
                        background: `linear-gradient(135deg, ${getSubjectTypeColor(entry.subject?.subject_type)} 0%, ${getSubjectTypeColor(entry.subject?.subject_type)}aa 100%)` 
                      }}
                    >
                      <div style={{ fontWeight: 'bold', fontSize: '13px' }}>
                        {entry.subject_name}
                      </div>
                      <div style={{ fontSize: '11px', opacity: 0.9 }}>
                        {entry.teacher_name}
                      </div>
                      <div style={{ fontSize: '10px', opacity: 0.8 }}>
                        {entry.room_name}
                      </div>
                      {entry.batch_name && (
                        <Tag size="small" style={{ 
                          fontSize: '9px', 
                          margin: '2px 0 0 0',
                          background: 'rgba(255,255,255,0.2)',
                          border: 'none',
                          color: 'white'
                        }}>
                          {entry.batch_name}
                        </Tag>
                      )}
                    </div>
                  ) : (
                    <div style={{ color: '#ccc', fontSize: '12px' }}>Free</div>
                  )}
                </div>
              );
            })}
          </React.Fragment>
        ))}
      </div>
    </Card>
  );
};

export default TimetableGrid;