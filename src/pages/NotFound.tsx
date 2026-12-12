import { Link } from 'react-router-dom'
import { Empty } from '../components/States'

export default function NotFound() {
  return (
    <Empty title="Page not found">
      <Link to="/">Go back to the front page</Link>
    </Empty>
  )
}
